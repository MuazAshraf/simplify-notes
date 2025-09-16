"""
PDF Splitting functionality using iLovePDF API
"""
import requests
import json
import os
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import logging

from config.config import ILOVEPDF_API_KEY, SPLIT_DIR

class PDFSplitter:
    """Handles PDF splitting using iLovePDF API"""

    def __init__(self, api_key: str = ILOVEPDF_API_KEY):
        self.api_key = api_key
        self.base_url = "https://api.ilovepdf.com"
        self.logger = logging.getLogger(__name__)

    def _get_auth_token(self) -> str:
        """Get authentication token from iLovePDF API"""
        url = f"{self.base_url}/v1/auth"
        headers = {"Content-Type": "application/json"}
        data = {"public_key": self.api_key}

        try:
            response = requests.post(url, headers=headers, json=data)
            response.raise_for_status()
            return response.json()["token"]
        except requests.RequestException as e:
            self.logger.error(f"Failed to get auth token: {e}")
            raise

    def _start_task(self, tool: str = "split") -> str:
        """Start a new task and get task ID"""
        token = self._get_auth_token()
        url = f"{self.base_url}/v1/start/{tool}"
        headers = {"Authorization": f"Bearer {token}"}

        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            return response.json()["task"]
        except requests.RequestException as e:
            self.logger.error(f"Failed to start task: {e}")
            raise

    def _upload_file(self, task_id: str, file_path: str) -> str:
        """Upload PDF file to iLovePDF"""
        token = self._get_auth_token()
        url = f"{self.base_url}/v1/upload"
        headers = {"Authorization": f"Bearer {token}"}

        with open(file_path, 'rb') as file:
            files = {"file": file}
            data = {"task": task_id}

            try:
                response = requests.post(url, headers=headers, files=files, data=data)
                response.raise_for_status()
                return response.json()["server_filename"]
            except requests.RequestException as e:
                self.logger.error(f"Failed to upload file: {e}")
                raise

    def _process_split(self, task_id: str, server_filename: str,
                      mode: str = "ranges", **kwargs) -> None:
        """Process the PDF split with specified parameters"""
        token = self._get_auth_token()
        url = f"{self.base_url}/v1/process"
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }

        # Prepare process data based on mode
        process_data = {
            "task": task_id,
            "tool": "split",
            "files": [{"server_filename": server_filename, "filename": "input.pdf"}]
        }

        if mode == "ranges":
            if "ranges" not in kwargs:
                raise ValueError("ranges parameter required for ranges mode")
            process_data["ranges"] = kwargs["ranges"]
        elif mode == "fixed_range":
            process_data["fixed_range"] = kwargs.get("fixed_range", 20)
        elif mode == "remove_pages":
            if "remove_pages" not in kwargs:
                raise ValueError("remove_pages parameter required for remove_pages mode")
            process_data["remove_pages"] = kwargs["remove_pages"]
        elif mode == "filesize":
            process_data["filesize"] = kwargs.get("filesize", 1)  # MB

        if kwargs.get("merge_after", False):
            process_data["merge_after"] = True

        try:
            response = requests.post(url, headers=headers, json=process_data)
            response.raise_for_status()
        except requests.RequestException as e:
            self.logger.error(f"Failed to process split: {e}")
            raise

    def _download_results(self, task_id: str, output_dir: str) -> List[str]:
        """Download the split PDF files"""
        token = self._get_auth_token()
        url = f"{self.base_url}/v1/download/{task_id}"
        headers = {"Authorization": f"Bearer {token}"}

        try:
            response = requests.get(url, headers=headers)
            response.raise_for_status()

            # Save the zip file
            zip_path = os.path.join(output_dir, f"split_results_{task_id}.zip")
            with open(zip_path, 'wb') as f:
                f.write(response.content)

            # Extract the zip file
            import zipfile
            extracted_files = []
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(output_dir)
                extracted_files = zip_ref.namelist()

            # Clean up zip file
            os.remove(zip_path)

            # Return full paths of extracted files
            return [os.path.join(output_dir, f) for f in extracted_files if f.endswith('.pdf')]

        except requests.RequestException as e:
            self.logger.error(f"Failed to download results: {e}")
            raise

    def split_pdf(self, input_pdf: str, mode: str = "ranges",
                  output_dir: str = SPLIT_DIR, **kwargs) -> Tuple[List[str], Dict]:
        """
        Main method to split PDF

        Args:
            input_pdf: Path to input PDF file
            mode: Split mode ('ranges', 'fixed_range', 'remove_pages', 'filesize')
            output_dir: Directory to save split files
            **kwargs: Additional parameters based on mode

        Returns:
            Tuple of (list of output file paths, metadata dict)
        """
        if not os.path.exists(input_pdf):
            raise FileNotFoundError(f"Input PDF not found: {input_pdf}")

        os.makedirs(output_dir, exist_ok=True)

        self.logger.info(f"Starting PDF split: {input_pdf}")
        self.logger.info(f"Mode: {mode}, Output: {output_dir}")

        try:
            # Start task
            task_id = self._start_task("split")
            self.logger.info(f"Task started: {task_id}")

            # Upload file
            server_filename = self._upload_file(task_id, input_pdf)
            self.logger.info(f"File uploaded: {server_filename}")

            # Process split
            self._process_split(task_id, server_filename, mode, **kwargs)
            self.logger.info("Processing split...")

            # Wait a moment for processing
            time.sleep(2)

            # Download results
            output_files = self._download_results(task_id, output_dir)

            # Generate metadata
            metadata = {
                "task_id": task_id,
                "input_file": input_pdf,
                "output_dir": output_dir,
                "mode": mode,
                "parameters": kwargs,
                "output_files": output_files,
                "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
            }

            self.logger.info(f"Split completed: {len(output_files)} files created")
            return output_files, metadata

        except Exception as e:
            self.logger.error(f"PDF split failed: {e}")
            raise

    def create_chapters_index(self, output_files: List[str],
                            metadata: Dict, index_file: str = None) -> str:
        """Create a chapters.json index file"""
        if index_file is None:
            index_file = os.path.join(metadata["output_dir"], "chapters.json")

        chapters_data = {
            "source_pdf": metadata["input_file"],
            "split_timestamp": metadata["timestamp"],
            "split_mode": metadata["mode"],
            "split_parameters": metadata["parameters"],
            "total_chapters": len(output_files),
            "chapters": []
        }

        for i, file_path in enumerate(output_files, 1):
            chapter_info = {
                "chapter_number": i,
                "filename": os.path.basename(file_path),
                "full_path": file_path,
                "file_size": os.path.getsize(file_path) if os.path.exists(file_path) else 0
            }

            # Try to extract page range from filename
            basename = os.path.basename(file_path)
            if "_pages_" in basename:
                try:
                    page_part = basename.split("_pages_")[1].split(".pdf")[0]
                    if "-" in page_part:
                        start, end = page_part.split("-")
                        chapter_info["page_range"] = f"{start}-{end}"
                    else:
                        chapter_info["page_range"] = page_part
                except:
                    chapter_info["page_range"] = "unknown"

            chapters_data["chapters"].append(chapter_info)

        # Save index file
        with open(index_file, 'w') as f:
            json.dump(chapters_data, f, indent=2)

        self.logger.info(f"Chapters index created: {index_file}")
        return index_file


def split_pdf_by_ranges(input_pdf: str, ranges: str, output_dir: str = SPLIT_DIR) -> Tuple[List[str], str]:
    """
    Convenience function to split PDF by page ranges

    Args:
        input_pdf: Path to input PDF
        ranges: Page ranges (e.g., "1-22,23-48,49-75")
        output_dir: Output directory

    Returns:
        Tuple of (output files list, chapters index path)
    """
    splitter = PDFSplitter()
    output_files, metadata = splitter.split_pdf(
        input_pdf,
        mode="ranges",
        ranges=ranges,
        output_dir=output_dir
    )
    index_path = splitter.create_chapters_index(output_files, metadata)
    return output_files, index_path


def split_pdf_fixed_chunks(input_pdf: str, pages_per_chunk: int = 20,
                          output_dir: str = SPLIT_DIR) -> Tuple[List[str], str]:
    """
    Convenience function to split PDF into fixed-size chunks

    Args:
        input_pdf: Path to input PDF
        pages_per_chunk: Number of pages per chunk
        output_dir: Output directory

    Returns:
        Tuple of (output files list, chapters index path)
    """
    splitter = PDFSplitter()
    output_files, metadata = splitter.split_pdf(
        input_pdf,
        mode="fixed_range",
        fixed_range=pages_per_chunk,
        output_dir=output_dir
    )
    index_path = splitter.create_chapters_index(output_files, metadata)
    return output_files, index_path