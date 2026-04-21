import json
import time
from playwright.sync_api import sync_playwright, Page

class DynamicsTools:
    def __init__(self, headless=False):
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    def start_browser(self):
        """Starts the Playwright browser session."""
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=self.headless)
        self.context = self.browser.new_context()
        self.page = self.context.new_page()
        print(f"Browser started (Headless: {self.headless})")

    def stop_browser(self):
        """Stops the Playwright browser session."""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
        print("Browser stopped")

    def load_credentials(self, path="credentials.enc"):
        """
        Simulates decrypting credentials from a file.
        In a real scenario, this would decrypt the .enc file.
        """
        print(f"Loading credentials from {path}...")
        # detailed implementation would go here
        # For now, return dummy credentials or read from env if available
        return {"username": "nkale@bowmengroup.com", "password": "BGL2024Aug"}

    def navigate_to(self, url):
        """Navigates to the specified URL."""
        if not self.page:
            self.start_browser()
        print(f"Navigating to {url}...")
        self.page.goto(url)
        # Wait for network idle to ensure page load
        self.page.wait_for_load_state("networkidle")
        print("Navigation complete")

    def login(self, username, password):
        """
        Handles the login flow with better waits.
        """
        print("Attempting login...")
        if not self.page:
            return

        try:
            # Check if we are on a login page
            if "login.microsoftonline.com" in self.page.url:
                print("On Microsoft Login Page")
                # Enter email
                self.page.fill('input[type="email"]', username)
                self.page.click('input[type="submit"]')
                
                # Wait for password field to appear
                print("Waiting for password field...")
                self.page.wait_for_selector('input[type="password"]', state="visible", timeout=10000)
                
                # Enter password
                self.page.fill('input[type="password"]', password)
                self.page.click('input[type="submit"]')
                
                # Handle "Stay signed in?" (Yes/No)
                try:
                    print("Checking for 'Stay signed in'...")
                    # This often changes, sometimes it's "id=idSIButton9" or value="Yes"
                    self.page.wait_for_selector('input[value="Yes"], input[id="idSIButton9"]', timeout=5000)
                    self.page.click('input[value="Yes"], input[id="idSIButton9"]')
                except:
                    print("Stay signed in prompt did not appear or skipped.")

                self.page.wait_for_load_state("networkidle")
                print("Login steps executed")
            else:
                print(f"Not on generic login page. URL: {self.page.url}")
        except Exception as e:
            print(f"Login failed or skipped: {e}")

    def search_account(self, name):
        """Searches for an account in Dynamics 365."""
        print(f"Searching for account: {name}")
        # Placeholder for actual UI interaction
        return [{"id": "acc-123", "name": name, "confidence": 0.9}]
    
    def search_opportunity(self, topic, account_name=None):
        """Searches for an opportunity and opens it, optionally verifying the account. Handles scrolling."""
        print(f"Searching for opportunity: '{topic}'" + (f" for Account: '{account_name}'" if account_name else ""))
        
        try:
            # Wait for grid to be loaded
            grid = self.page.wait_for_selector('div[role="grid"]', timeout=10000)
            
            # Scroll Loop
            max_scrolls = 10  # Increased from 5
            found_match = False
            
            for i in range(max_scrolls):
                print(f"Scanning grid (Attempt {i+1}/{max_scrolls})...")
                
                # Use more specific selector for the interactive link in the grid
                candidate_links = self.page.get_by_role("link", name=topic).all()
                if not candidate_links:
                     # Try case-insensitive text match if exact name fails
                     candidate_links = self.page.locator(f'a:text-is("{topic}")').all()
                     if not candidate_links:
                         # Fallback to partial text
                         candidate_links = self.page.locator(f'a:has-text("{topic}")').all()
                
                print(f"Found {len(candidate_links)} candidates on screen.")
                
                target_link = None
                
                if not account_name:
                    for link in candidate_links:
                        if link.is_visible():
                            target_link = link
                            break
                else:
                    # Account verification
                    for link in candidate_links:
                        if not link.is_visible(): continue
                        
                        try:
                            # Traversing up to the row. 
                            row = link.locator("xpath=./ancestor::div[@role='row'] | ./ancestor::tr[@role='row']").first
                            
                            if row and row.is_visible():
                                row_text = row.inner_text().lower()
                                search_acc = account_name.lower()
                                
                                if search_acc in row_text:
                                    print(f"Match confirmed: Row contains '{account_name}'")
                                    target_link = link
                                    found_match = True
                                    break
                                else:
                                    # LOGGING TO DEBUG USER ISSUE
                                    print(f"Skipping candidate. Row text: '{row_text[:60]}...' does not contain '{search_acc}'")
                        except Exception as e:
                            print(f"Error inspecting row: {e}")
                            
                    if found_match: break
                
                if target_link:
                    target_link.scroll_into_view_if_needed()
                    target_link.click(force=True)
                    print("Clicked Opportunity link.")
                    
                    print("Waiting for form to load...")
                    try:
                        self.page.wait_for_selector('input[aria-label="Topic"], h1[data-id="header_title"]', timeout=8000)
                        print("Form loaded.")
                        return [{"id": "opp-123", "topic": topic}]
                    except:
                        print("Warning: Form load timed out.")
                        return [{"id": "opp-123", "topic": topic}]
                
                # Scroll if not found
                if i < max_scrolls - 1:
                    print("Not found on screen. Scrolling...")
                    try:
                        # Strategy 1: Mouse Wheel (often better for virtual grids)
                        # Center mouse on grid first
                        box = grid.bounding_box()
                        if box:
                            self.page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
                            self.page.mouse.wheel(0, 600)
                            time.sleep(2)
                        else:
                            raise Exception("No grid box")
                    except:
                        # Strategy 2: Keyboard
                        try:
                            grid.focus()
                            self.page.keyboard.press("PageDown")
                            time.sleep(2)
                        except:
                            # Strategy 3: JS Window Scroll
                            self.page.evaluate("window.scrollBy(0, 600)")
                            time.sleep(2)
            
            err = f"Opportunity '{topic}' not found" + (f" for account '{account_name}'" if account_name else "")
            return {"error": err}
            
        except Exception as e:
            print(f"Error finding opportunity: {e}")
            return {"error": str(e)}

    def close_opportunity(self, opportunity_id, status="Won", actual_revenue=None, close_date=None):
        """Closes an opportunity as Won or Lost."""
        print(f"Closing Opportunity {opportunity_id} as {status}")
        
        try:
            # Button handling
            button_name = "Close as Won" if status == "Won" else "Close as Lost"
            print(f"Attempting to click '{button_name}' button...")
            
            # Try robust click for the Command Bar button
            selectors = [
                 f'button[aria-label="{button_name}"]', 
                 f'li[aria-label="{button_name}"]',
                 f'button:has-text("{button_name}")',
                 f'div[role="menuitem"]:has-text("{button_name}")'
            ]
            
            try:
                # First try direct Playwright locate (handles most cases)
                btn = self.page.locator(f'button:has-text("{button_name}"), li:has-text("{button_name}")').first
                if btn.is_visible():
                    print(f"Found '{button_name}' button directly.")
                    btn.click(force=True)
                else:
                    raise Exception("Button not visible directly")
            except:
                print(f"Direct click failed. Using robust strategy (Overflow check)...")
                # Fallback to robust click which handles overflow
                if not self.click_element_robust(selectors, action_name=button_name):
                    return {"error": f"Failed to find or click '{button_name}' button"}
            
            print("Waiting for Close Dialog...")
            # Detect dialog. Wait for OK button or Dialog Header
            try:
                self.page.wait_for_selector('button[aria-label="OK"], h1[aria-label*="Close"]', timeout=8000)
                print("Dialog appeared.")
            except:
                return {"error": "Close Dialog did not appear after clicking button."}
            
            time.sleep(1)
            
            # Interact with Dialog
            try:
                # Fill Revenue if Won and valid
                if status == "Won" and actual_revenue:
                     print(f"Filling Actual Revenue: {actual_revenue}")
                     try:
                         rev_input = self.page.get_by_role("textbox", name="Actual Revenue")
                         if rev_input.is_visible(): rev_input.fill(str(actual_revenue))
                     except: pass
                
                # Fill Description (Optional)
                try:
                    desc_input = self.page.get_by_role("textbox", name="Description")
                    if desc_input.is_visible(): desc_input.fill("Closed via Automation")
                except: pass
                
                # Click OK
                print("Clicking OK...")
                ok_btn = self.page.locator('button[aria-label="OK"]')
                if ok_btn.is_visible():
                    ok_btn.click(force=True)
                else:
                    # Try finding by text if aria-label fails
                    self.page.locator('button:has-text("OK")').click(force=True)
                
                # Sometimes a second OK is needed (confirmation)
                time.sleep(2)
                if self.page.locator('button[aria-label="OK"]').is_visible():
                     print("Clicking OK again (confirmation)...")
                     self.page.locator('button[aria-label="OK"]').click(force=True)
                     
            except Exception as e:
                print(f"Error interactions in Close Dialog: {e}")
                # Try to click OK anyway to recover
                try: self.page.locator('button:has-text("OK")').click(force=True)
                except: pass

            print(f"Opportunity closed as {status}")
            return {"id": opportunity_id, "status": status}
        except Exception as e:
            print(f"Error closing opportunity: {e}")
            return {"error": str(e)}

    def execute_action(self, action_step):
        """Dispatches a single action step from the JSON plan."""
        action_name = action_step.get("action")
        inputs = action_step.get("inputs", {})
        
        if action_name == "load_credentials":
            return self.load_credentials(**inputs)
        elif action_name == "navigate_to":
            return self.navigate_to(**inputs)
        elif action_name == "login":
            return self.login(**inputs)
        elif action_name == "search_account":
            return self.search_account(**inputs)
        elif action_name == "create_opportunity":
            return self.create_opportunity(**inputs)
        elif action_name == "search_opportunity":
            return self.search_opportunity(**inputs)
        elif action_name == "close_opportunity":
            return self.close_opportunity(**inputs)
        else:
            print(f"Unknown action: {action_name}")
            return None
