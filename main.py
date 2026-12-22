from api import fetch_page

items, total = fetch_page(1, num_of_rows=1000, areaCode="1")
print(f"totalCount={total}")
for it in items:
    print(
        it["contentid"], it["title"],
        "|", it["addr1"], it["addr2"], it["zipcode"],
        "|", it["mapx"], it["mapy"],
        "|", it["lDongRegnCd"], it["lDongSignguCd"],
    )
