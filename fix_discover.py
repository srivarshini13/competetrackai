"""Fix the broken f-string in 5_Discover_Products.py"""
path = "pages/5_Discover_Products.py"

with open(path, "r", encoding="utf-8") as f:
    content = f.read()

# The broken block spans lines with the split f-string
bad = (
    "                    st.markdown(\n"
    "                        f'<div style=\"font-size:20px;font-weight:700;color:{color};\"\n"
    "                        f\"margin:4px 0\">{price_str}</div>',\n"
    "                        unsafe_allow_html=True,\n"
    "                    )"
)

good = (
    "                    div_html = '<div style=\"font-size:20px;font-weight:700;color:' + color + ';margin:4px 0\">' + price_str + '</div>'\n"
    "                    st.markdown(div_html, unsafe_allow_html=True)"
)

if bad in content:
    content = content.replace(bad, good)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print("Fixed successfully")
else:
    print("Pattern not found - printing context around line 269:")
    for i, line in enumerate(content.splitlines()[265:275], start=266):
        print(f"{i}: {repr(line)}")
