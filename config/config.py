"""
Configuration settings for the PDF Simplification Workflow
"""
import os
from datetime import datetime

# Project Configuration
PROJECT_NAME = os.getenv('PROJECT_NAME', 'simplified-app')
TECH_STACK = os.getenv('TECH_STACK', 'python')
DEMO_TYPE = os.getenv('DEMO_TYPE', 'fullstack')
DEMO_PORT = int(os.getenv('DEMO_PORT', '3000'))
BUILD_TIME = datetime.now().strftime("%Y-%m-%d %H:%M")

# Directory Paths
OUTPUT_DIR = "./output"
SPLIT_DIR = f"{OUTPUT_DIR}/split"
AI_DIR = f"{OUTPUT_DIR}/ai"
FINAL_DIR = f"{OUTPUT_DIR}/final"
LOGS_DIR = f"{OUTPUT_DIR}/logs"

# API Configuration
ILOVEPDF_API_KEY = os.getenv('ILOVEPDF_API_KEY', '')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY', '')

# Splitting Configuration
DEFAULT_SPLIT_MODE = 'ranges'  # ranges, fixed_range, remove_pages, filesize
DEFAULT_FIXED_RANGE = 20  # pages per chunk
DEFAULT_MERGE_AFTER = False

# AI Processing Configuration
DEFAULT_MODEL = 'claude-3-sonnet-20241022'  # or 'gpt-4-turbo'
MAX_TOKENS = 100000
TEMPERATURE = 0.3

# Quality Check Thresholds
MAX_GLOSSARY_TERMS = 20
MIN_SECTIONS_REQUIRED = ['one_line_idea', 'key_ideas', 'glossary', 'practice_questions']
MAX_PARAGRAPH_LENGTH = 500  # characters

# Output Configuration
INCLUDE_DOCX = True
INCLUDE_INDIVIDUAL_PDFS = True
INCLUDE_COMBINED_PDF = True

# Logging Configuration
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(levelname)s - %(message)s'