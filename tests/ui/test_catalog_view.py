from pages.catalog_page import CatalogPage
from playwright.sync_api import Page, expect

from qg.config import get_settings


def test_catalog_page_loads_and_exposes_search(page:Page) -> None:
    """Verify the storefront loads and search input is accessible."""
    settings = get_settings()
    catalog = CatalogPage(page=page, settings=settings)

    catalog.open()
    catalog.dismiss_welcome_banner_if_present()

    expect(catalog.search_input()).to_be_visible()