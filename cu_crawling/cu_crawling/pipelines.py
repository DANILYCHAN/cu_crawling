from itemadapter import ItemAdapter
from pymongo import MongoClient


class MongoPipeline:
    mongo_db: str
    mongo_uri: str

    def __init__(self):
        self.mongo_db = "items"
        self.mongo_uri = f"mongodb://da.anisimov:abc123@localhost:27017/{self.mongo_db}?authSource=admin"
        self.client = MongoClient(self.mongo_uri)
        self.db = self.client[self.mongo_db]

    def process_item(self, item, _):
        if item:
            self.db["collection"].insert_one(ItemAdapter(item).asdict())

    def close_spider(self, *_):
        self.client.close()

    # def open_spider(self, spider): ...


class CuCrawlingPipeline:
    def process_item(self, item: dict[str, str], spider):
        address = item.get("address")
        if isinstance(address, str):
            prefix = "  —  "
            if address.startswith(prefix):
                item["address"] = address.replace(prefix, "")

        org_description = item.get("org_description")
        if isinstance(org_description, str):
            item["org_description"] = org_description.replace("\n", " ").strip()

        item["merchant_name"] = item["merchant_name"].strip()

        return item
