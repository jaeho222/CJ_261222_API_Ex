from api import fetch_page

items, total = fetch_page(1, num_of_rows=3, areaCode="1")
print(f"totalCount={total}")
for it in items:
    print(it["contentid"], it["title"])
