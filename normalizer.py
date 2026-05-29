import unicodedata
import re
# from bs4 import BeautifulSoup
import html

#input
payload = {
  "document_id": "test_012",
  "location": "input/realistic.docx",
  "text": "<h1> Vehicle Overview </h1>\n\n<p>BMW&nbsp;M5 delivers exceptional\u200b performance.</p>\n<table_ref    id = \"table_1\" />\n<h2>Engineering Notes</h2>\n<p>The Porsche&nbsp;911 GT3 RS emphasizes track-focused aerodynamics.</p>",
  "client_name": "realistic_client",
  "year": 2024,
  "tables": [
    {
      "id": "table_1",
      "source_page": 1,
      "title": "",
      "caption": "",
      "headers": ["Model", "Power"],
      "rows": [
        {
          "Model": "BMW M5",
          "Power": "617 HP"
        }
      ],
      "raw_text": "BMW M5 | 617 HP"
    }
  ]
}

# Loading raw text
def load_raw_text(json_object):
  return json_object["text"]

# Normalize unicode text
def normalize_unicode(text):
    return unicodedata.normalize("NFKC", text)

# Normalize line endings
def normalize_line_endings(text):
    return text.replace("\r\n", "\n").replace("\r", "\n")

# Html entity decoding
def html_entity_decoding(text):
   return html.unescape(text)

# Remove invisible control characters
def remove_invisible_chars(text):

    invisible_chars = [
        "\u200b",  # zero width space
        "\u200c",
        "\u200d",
        "\ufeff",
        "\u00ad"   # soft hyphen
    ]

    for char in invisible_chars:
        text = text.replace(char, "")
    
    return text

# Normalize excessive heading spacing
def normalize_heading_spacing(text):

    # Normalize spacing inside heading tags
    pattern = r"<(h[1-6])>\s*(.*?)\s*</\1>"

    def replacer(match):

        tag = match.group(1)
        content = match.group(2).strip()

        return f"<{tag}>{content}</{tag}>"

    return re.sub(pattern, replacer, text, flags=re.DOTALL)

# Normalize all <table_ref> to one canonical format
def normalize_table_refs(text):
    pattern = r"<table_ref\s+id\s*=\s*['\"](.*?)['\"]\s*/>"

    def replacer(match):
        table_id = match.group(1).strip()
        return f"<table_ref id='{table_id}'/>"
    
    return re.sub(pattern, replacer, text)

#Preserving semantic boundaries
def preserve_semantic_boundaries(text):

    tags = [
        "h1", "h2", "h3",
        "p",
        "table_ref"
    ]

    for tag in tags:

        # opening tag
        text = re.sub(
            fr"<{tag}",
            f"\n<{tag}",
            text
        )

        # closing tag
        if tag != "table_ref":

            text = re.sub(
                fr"</{tag}>",
                f"</{tag}>\n",
                text
            )

    return text

# WhiteSpace Normalization
def normalize_whitespace(text):
    text = re.sub(r"[ \t]+", " ", text)

    text = re.sub(r"\n\s*\n+", "\n\n", text)

    return text.strip()

# Final cleanup removing \t, \n
def compact_html_structure(text):

    # Remove newlines between HTML tags
    text = re.sub(r">\s+<", "><", text)

    # Remove tabs
    text = text.replace("\t", " ")

    # Collapse multiple spaces
    text = re.sub(r"[ ]{2,}", " ", text)

    return text.strip()

#Update payload
def update_text_payload(text):
    payload["text"] = text

def main():
    raw_text = load_raw_text(payload)
    # print(raw_text)
    unicode_normalized_text = normalize_unicode(raw_text)
    line_endings_normalized_text = normalize_line_endings(unicode_normalized_text)
    html_entity_decoded_text = html_entity_decoding(line_endings_normalized_text)
    invisible_char_removed_text = remove_invisible_chars(html_entity_decoded_text)
    heading_spacing_normalized_text = normalize_heading_spacing(invisible_char_removed_text)
    table_ref_handled_text = normalize_table_refs(heading_spacing_normalized_text)
    semantic_boundaries_handled_text = preserve_semantic_boundaries(table_ref_handled_text)
    whitespace_removed_text = normalize_whitespace(semantic_boundaries_handled_text)
    normalized_text = compact_html_structure(whitespace_removed_text)
    # print(normalized_text)
    update_text_payload(normalized_text)

if __name__ == "__main__":
    print(payload)
    main()
    print(payload)
