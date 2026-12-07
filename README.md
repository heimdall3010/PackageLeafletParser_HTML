# PackageLeafletParser_HTML

## Description

PackageLeafletParser_HTML is a Python-based HTML parser specifically developed for package leaflets obtained from the [PatientenInfo-Service](https://www.patienteninfo-service.de/).

The parser is adapted to the HTML structure of the package leaflets provided by this website. It extracts their textual content using BeautifulSoup and converts it into a structured JSON format designed for further natural language processing (NLP) and Retrieval-Augmented Generation (RAG).

The original German text is retained, while the JSON keys are defined in English. Each chapter is stored as a single string containing its heading and text to facilitate subsequent chunking, embedding generation and retrieval.

## Features

- Extraction of the source, medication title, general user advice, table of contents, chapter content and last revision statement.
- Dynamic detection of the number of chapters.
- Preservation of the original reading order.
- Normalization of whitespace and formatting of paragraphs, lists, tables and emphasized text.
- UTF-8 JSON output.
- Processing of individual HTML files or all HTML files in a directory.
- Automatic creation of the output directory.

## Requirements

- Python 3.9 or later
- BeautifulSoup4

## Installation

Install the required Python package:

```bash
pip install beautifulsoup4
```

## Project Structure

```text
PackageLeafletParser_HTML/
├── html_parser.py
├── README.md
├── html/
│   └── example.html
└── json/
    └── example.json
```

The `html/` directory contains the original HTML package leaflets. The `json/` directory is created automatically and contains the corresponding JSON files.

## Usage

Place the downloaded HTML package leaflets in the `html/` directory and run the following command from the project directory:

```bash
python html_parser.py
```

### Parse a Single HTML File

```python
from html_parser import parse_single_html

parse_single_html("html/example.html")
```

### Parse All HTML Files

```python
from html_parser import parse_all_html

parse_all_html("html")
```

The parser works with local HTML files. It does not automatically download package leaflets or crawl the website.

## JSON Structure

Each HTML file is converted into a JSON file with the same filename stem.

```json
{
    "source": "PatientenInfoService - Informationen für Patienten",
    "title": "Medication title",
    "user_advice": "General user advice",
    "toc": [
        "1. Chapter heading",
        "2. Chapter heading"
    ],
    "content": {
        "chapter_1": "Chapter heading\n\nChapter content",
        "chapter_2": "Chapter heading\n\nChapter content"
    },
    "last_update": "Original revision statement"
}
```

The number of chapters is determined dynamically. Line breaks (`\n`) and tab characters (`\t`) are retained as structural information to support subsequent text processing and chunking. The JSON files are intended as an intermediate representation; chunking, vectorization and retrieval are not implemented by this parser.

## Limitations

- The parser is adapted specifically to the HTML templates of the PatientenInfo-Service website. Other HTML structures or future template changes may require adjustments.
- Images and text embedded in images are not extracted. OCR is not implemented.
- The separate product information block (`.pil-header-top`) is not included in the current JSON schema, since this information is presented in the first section.
- Table contents are represented as text rather than as structured JSON tables.
- The last revision statement is extracted only if the expected German phrase is found.

## Disclaimer

This project is intended solely for research purposes. It is not intended to serve as a medical device or to be used for clinical purposes, medical decision-making, diagnosis, treatment or the provision of medical advice.

The software and its generated output are provided as is, without any warranty or guarantee of accuracy, completeness, currency, reliability or fitness for a particular purpose. Extracted information may contain errors or omissions and should always be verified against the original, up-to-date package leaflet.

No affiliation with or endorsement by PatientenInfo-Service or Rote Liste Service GmbH is claimed. Rights to the original package leaflet content remain with the respective rights holders.

## Author

Developed by Deniz Inan.
