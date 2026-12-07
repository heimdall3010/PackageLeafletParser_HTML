import json
import re
from pathlib import Path

from bs4 import BeautifulSoup, Tag


def load_html(filename: str) -> BeautifulSoup:
    """
    Description:
        Read a local UTF-8 HTML file and create a BeautifulSoup object.

    Parameter:
        filename (str): Path to the HTML file.

    Output:
        BeautifulSoup: Parsed HTML document.
    """
    with open(filename, "r", encoding="utf-8") as file:
        return BeautifulSoup(file, "html.parser")


def clean_text(element: Tag) -> str:
    """
    Description:
        Extract text from an HTML element and normalize whitespace.

    Parameter:
        element (Tag): HTML element containing text.

    Output:
        str: Cleaned text without redundant whitespace.
    """
    return " ".join(element.get_text().split())


def chapter_text(chapter: Tag) -> str:
    """
    Description:
        Extract chapter text in reading order, remove its heading,
        and format paragraphs, lists, tables and strong elements.
        Modifies the supplied HTML element.

    Parameter:
        chapter (Tag): Element with the class pil-content-chapter.

    Output:
        str: Formatted chapter body without its main heading.
    """
    # Remove the chapter heading; crawl_html adds it to the final string.
    chapter.find("h3").decompose()

    # Normalize HTML indentation before adding our own line breaks.
    for node in list(chapter.find_all(string=True)):
        node.replace_with(re.sub(r"\s+", " ", str(node)))

    for br in chapter.find_all("br"):
        br.replace_with("\n")

    # Keep paragraphs, list items and table rows in reading order.
    for tag in chapter.find_all(["p", "li", "tr"]):
        tag.insert_after(" " if tag.name == "p" and tag.find_parent("td") else "\n")

    for cell in chapter.find_all(["td", "th"]):
        if cell.find_next_sibling(["td", "th"]):
            cell.insert_after("\t")

    # Required formatting for every strong element.
    for strong in chapter.find_all("strong"):
        strong.insert_before("\n\n")
        strong.insert_after("\n")

    text = chapter.get_text()
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r" {2,}", " ", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip(" ")


def crawl_html(filename: str) -> dict:
    """
    Description:
        Extract the leaflet from HTML and organize it for later chunking.
        Each chapter contains its heading and body in a single string.

    Parameter:
        filename (str): Path to the HTML file.

    Output:
        dict: Structured leaflet with source, title, user_advice,
              toc, content and last_update.
    """
    soup = load_html(filename)

    # Header information.
    source = clean_text(soup.find("h1"))
    title = clean_text(soup.find("h2"))

    # General user advice.
    advice = soup.select_one(".pil-useradvice")
    leaflet_heading = clean_text(soup.select_one(".pil-headline h2"))
    advice_lines = [leaflet_heading, clean_text(advice.find("h3"))]

    for point in advice.select("p, li"):
        if point.name == "p" and point.find_parent("li"):
            continue  # Avoid duplicate text from paragraphs inside list items.
        text = clean_text(point)
        if text:
            advice_lines.append("- " + re.sub(r"^[-–—•]\s+", "", text))

    # Table of contents (original numbered headings).
    toc = [
        clean_text(entry)
        for entry in soup.select(".toc .toc-entry")
    ]

    # Last update: retain the complete original sentence.
    full_text = clean_text(soup.select_one(".pil-content"))
    match = re.search(
        r"Diese Packungsbeilage wurde zuletzt überarbeitet[^.]*\.",
        full_text,
    )
    last_update = match.group(0) if match else None

    # Main content: one string per chapter, including its heading.
    content = {}
    for number, chapter in enumerate(
        soup.select(".pil-content .pil-content-chapter"), start=1
    ):
        heading = clean_text(chapter.find("h3"))
        text = chapter_text(chapter).lstrip("\n")
        content[f"chapter_{number}"] = f"{heading}\n\n{text}"

    return {
        "source": source,
        "title": title,
        "user_advice": "\n".join(advice_lines),
        "toc": toc,
        "content": content,
        "last_update": last_update,
    }


def create_json(crawled_html_file: dict, filename: str) -> Path:
    """
    Description:
        Create the json folder if needed and save the dictionary as
        a UTF-8 JSON file using the original filename stem.

    Parameter:
        crawled_html_file (dict): Extracted leaflet data.
        filename (str): Original HTML file path.

    Output:
        Path: Path to the generated JSON file.
    """
    folder = Path("json")
    folder.mkdir(exist_ok=True)
    path = folder / (Path(filename).stem + ".json")

    with open(path, "w", encoding="utf-8") as file:
        json.dump(crawled_html_file, file, ensure_ascii=False, indent=4)

    return path


def parse_single_html(filename: str) -> Path:
    """
    Description:
        Run the complete parsing pipeline for a single HTML file.

    Parameter:
        filename (str): Path to the HTML file.

    Output:
        Path: Path to the generated JSON file.
    """
    return create_json(crawl_html(filename), filename)


def parse_all_html(filename: str = "html") -> list[Path]:
    """
    Description:
        Parse every .html file in the specified folder.

    Parameter:
        filename (str): Path to the HTML folder. Defaults to "html".

    Output:
        list[Path]: Paths to all generated JSON files.
    """
    return [
        parse_single_html(str(path))
        for path in sorted(Path(filename).glob("*.html"))
    ]


def main() -> None:
    """
    Description:
        Start the parser and process all HTML files in the html folder.

    Parameter:
        None.

    Output:
        None. Writes the generated JSON files to disk.
    """
    parse_all_html("html")


if __name__ == "__main__":
    main()
