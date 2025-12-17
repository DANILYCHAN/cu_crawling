from typing import TYPE_CHECKING

from scrapy.spiders import SitemapSpider

if TYPE_CHECKING:
    from scrapy.http import Response


class MerchantpointRuSpider(SitemapSpider):
    name = "merchantpoint_ru"
    allowed_domains = ["merchantpoint.ru"]

    sitemap_urls = ("https://merchantpoint.ru/sitemap/brands.xml",)

    custom_settings = {
        "ITEM_PIPELINES": {
            "cu_crawling.pipelines.CuCrawlingPipeline": 300,
        },
        "CLOSESPIDER_ITEMCOUNT": 30,
    }

    def parse(self, response: "Response"):
        org_description = " ".join(
            response.xpath(
                "//div[contains(@class, 'description_brand')]//text()"
            ).getall()
        )
        merchant_urls = response.xpath(
            "//table[@class='finance-table']//a/@href"
        ).getall()

        yield from response.follow_all(
            urls=merchant_urls,
            cb_kwargs={"org_description": org_description},
            callback=self.parse_merchant,
        )

    def parse_merchant(self, response: "Response", org_description: str):
        return {
            "merchant_name": response.xpath("//h1/text()").get(),
            "mcc": response.xpath("//section[@id='description']//p/a/text()").get(),
            "address": response.xpath("//div//p[contains(., 'Адрес')]/text()").get(),
            "geo_coordinates": response.xpath(
                "//div//p[contains(., 'Гео')]/text()"
            ).get(),
            "org_name": response.xpath("//p/a[contains(@href,'brand')]/text()").get(),
            "org_description": org_description,
            "source_url": response.url,
        }
