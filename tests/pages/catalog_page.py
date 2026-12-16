from playwright.sync_api import Locator, Page

from qg.config import Settings


class CatalogPage:
    """Page object representing the storefront catalog view."""

    def __init__(self, page: Page, settings: Settings) -> None:
        self._page = page
        self._settings = settings

    def open(self) -> None:
        """Navigate to the application home page."""
        self._page.goto(self._settings.base_url, wait_until="domcontentloaded")

    def dismiss_welcome_banner_if_present(self) -> None:
        """Close the initial modal/banner when displayed by the SUT."""
        dismiss_button: Locator = self._page.get_by_role("button", name="Close Welcome Banner")
        
        try:
            dismiss_button.wait_for(state="visible", timeout=3000)
            dismiss_button.click()
        except Exception:
            pass

    def search_input(self) -> Locator:
        """Return the search input locator on the catalog page."""
        return self._page.get_by_role("button", name="Open search")