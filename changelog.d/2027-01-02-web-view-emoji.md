# Fixed (2027-01-02, emoji in the web view)

- The browser views can show emoji and symbols again. Since the web view asks Google for nothing, they appeared as boxes.
  `python scripts/web_fonts.py` fetches the fonts once, by the hub's checksums. Chinese and Japanese characters stay boxes in
  the browser. The packages hold no browser view, so nothing changes in them.
