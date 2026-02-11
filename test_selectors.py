"""
Test Script for Fieldwire Scraper
Use this to verify selectors and functionality before running the full scrape
"""

import asyncio
from playwright.async_api import async_playwright
from config import SELECTORS, TIMING

async def test_selectors():
    """Test that selectors work correctly"""
    
    print("="*60)
    print("Fieldwire Scraper - Selector Test")
    print("="*60)
    
    email = input("Enter your Fieldwire email: ").strip()
    password = input("Enter your Fieldwire password: ").strip()
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(viewport={'width': 1920, 'height': 1080})
        page = await context.new_page()
        
        try:
            # Test 1: Login
            print("\n[TEST 1] Testing login...")
            await page.goto('https://app.fieldwire.com/auth/sign_in', wait_until='networkidle')
            
            email_input = await page.query_selector(SELECTORS['email_input'])
            continue_button = await page.query_selector(SELECTORS['continue_button'])
            
            if not email_input:
                print("Email input not found! Update selector: 'email_input'")
                return
            print("Email input found")
            
            # Perform login
            await page.fill(SELECTORS['email_input'], email)
            await page.click(SELECTORS['continue_button'])
            await asyncio.sleep(1)

            password_input = await page.query_selector(SELECTORS['password_input'])
            login_button = await page.query_selector(SELECTORS['login_button'])

            if not password_input:
                print("Password input not found! Update selector: 'password_input'")
                return
            print("Password input found")
            
            if not login_button:
                print("Login button not found! Update selector: 'login_button'")
                return
            print("Login button found")
            
            await page.fill(SELECTORS['password_input'], password)
            await page.click(SELECTORS['login_button'])
            await page.wait_for_load_state('networkidle')
            
            # Verify login success
            try:
                await page.wait_for_selector(SELECTORS['login_success'], timeout=10000)
                print("Login successful!")
            except:
                print("Login verification failed! Update selector: 'login_success'")
                print("   Current page URL:", page.url)
                input("Press Enter to continue (check the browser window)...")
            
            # Test 2: Projects
            print("\n[TEST 2] Testing project selectors...")
            await page.goto(SELECTORS['projects_url'], wait_until='networkidle')
            
            projects = await page.query_selector_all(SELECTORS['project_links'])
            if not projects:
                print("No projects found! Update selector: 'project_links'")
                print("   Try inspecting a project link in the browser")
                input("Press Enter to continue...")
                return
            
            print(f"Found {len(projects)} projects")
            
            # Collect project data before navigating
            project_data = []
            for i, proj in enumerate(projects, 1):
                name = await proj.inner_text()
                href = await proj.get_attribute('href')
                project_data.append({
                    'index': i,
                    'name': name.strip(),
                    'href': href if href and href.startswith('http') else f"https://app.fieldwire.com{href}" if href else None
                })
                print(f"  {i}. {name.strip()}")
            
            # Test 3: Navigate through all projects
            print(f"\n[TEST 3] Navigating through {len(project_data)} projects...")
            print("="*60)
            
            visited_projects = set()
            total_tasks_viewed = 0
            
            for project in project_data:
                project_name = project['name']
                
                # Skip if already visited
                if project_name in visited_projects:
                    print(f"\nSkipping duplicate project: {project_name}")
                    continue
                
                print(f"\n[Project {project['index']}/{len(project_data)}] {project_name}")
                print("-" * 60)
                
                # Navigate to project
                if project['href']:
                    await page.goto(project['href'], wait_until='networkidle')
                else:
                    await page.goto(SELECTORS['projects_url'], wait_until='networkidle')
                    await asyncio.sleep(1)
                    project_link = await page.query_selector(f"text='{project_name}'")
                    if project_link:
                        await project_link.click()
                        await page.wait_for_load_state('networkidle')
                
                await asyncio.sleep(TIMING['after_login'])
                visited_projects.add(project_name)
                print(f"Entered project: {project_name}")
                
                # Click Tasks tab
                try:
                    await page.click(SELECTORS['tasks_tab'], timeout=5000)
                    await asyncio.sleep(1)
                    print("Tasks tab clicked")
                except:
                    print("Tasks tab not found (may already be selected)")
                
                # Click All Tasks
                try:
                    await page.click(SELECTORS['all_tasks_button'], timeout=3000)
                    await asyncio.sleep(1)
                    print("All Tasks clicked")
                except:
                    print("All Tasks button not found (may already be showing all)")
                
                # Wait for tasks to load
                await asyncio.sleep(2)
                
                # Find all task cards using the selector based on your HTML
                task_card_selectors = [
                    'div.task-item.move',
                    SELECTORS.get('task_links', ''),
                    'div.task-item',
                    '[class*="task-item"]'
                ]
                
                tasks = []
                for selector in task_card_selectors:
                    if selector:
                        tasks = await page.query_selector_all(selector)
                        if tasks:
                            print(f"Found tasks using selector: {selector}")
                            break
                
                if not tasks:
                    print("No tasks found in this project")
                    print("   Current page URL:", page.url)
                else:
                    print(f"Found {len(tasks)} tasks")
                    
                    # Collect task data before clicking
                    task_data = []
                    for i, task in enumerate(tasks, 1):
                        try:
                            # Get task name from the div with data-e2e attribute
                            task_name_elem = await task.query_selector('[data-e2e*="task-name"]')
                            if task_name_elem:
                                task_name = await task_name_elem.inner_text()
                            else:
                                task_name = await task.get_attribute('title')
                            
                            if not task_name:
                                task_name = f"Task {i}"
                            
                            task_data.append({
                                'index': i,
                                'name': task_name.strip()
                            })
                        except Exception as e:
                            print(f"   Could not extract name from task {i}: {e}")
                            task_data.append({
                                'index': i,
                                'name': f"Task {i}"
                            })
                    
                    print(f"Collected {len(task_data)} tasks to visit")
                    
                    # Navigate through each task
                    visited_task_names = set()
                    
                    for task_info in task_data:
                        task_name = task_info['name']
                        task_index = task_info['index']
                        
                        # Skip duplicates
                        if task_name in visited_task_names:
                            print(f"\n   Skipping duplicate task: {task_name}")
                            continue
                        
                        print(f"\n   [Task {task_index}/{len(task_data)}] {task_name[:60]}")
                        
                        try:
                            # Re-query all tasks to get fresh elements
                            current_tasks = await page.query_selector_all('div.task-item.move')
                            
                            if task_index <= len(current_tasks):
                                target_task = current_tasks[task_index - 1]
                                
                                # Click the task
                                await target_task.click()
                                await asyncio.sleep(TIMING.get('after_task_click', 2))
                                
                                visited_task_names.add(task_name)
                                total_tasks_viewed += 1
                                print(f"   Opened task")
                                
                                # Close the task using the close button selector from your HTML
                                closed = False
                                
                                # Try clicking the close button
                                close_selectors = [
                                    'div.close-modal[data-e2e="task-edit-dismiss"]',
                                    'div.close-modal',
                                    '[data-dismiss="modal"]',
                                    'div[aria-hidden="true"][data-dismiss="modal"]'
                                ]
                                
                                for close_sel in close_selectors:
                                    try:
                                        await page.click(close_sel, timeout=3000)
                                        await asyncio.sleep(1)
                                        print(f"   Closed task with close button")
                                        closed = True
                                        break
                                    except:
                                        continue
                                
                                # Fallback: try Escape key
                                if not closed:
                                    try:
                                        await page.keyboard.press('Escape')
                                        await asyncio.sleep(1)
                                        print(f"   Closed task with Escape key")
                                        closed = True
                                    except:
                                        pass
                                
                                if not closed:
                                    print(f"   Warning: Could not close task, continuing...")
                            else:
                                print(f"   Task index out of range")
                        
                        except Exception as e:
                            print(f"   Error viewing task: {e}")
                    
                    print(f"\nViewed {len(visited_task_names)} unique tasks in {project_name}")
                
                # Navigate back to projects page
                print(f"Returning to projects page...")
                await page.goto(SELECTORS['projects_url'], wait_until='networkidle')
                await asyncio.sleep(2)
                print(f"Back at projects page\n")
            
            print("\n" + "="*60)
            print("SELECTOR TEST COMPLETE!")
            print("="*60)
            print(f"\nSuccessfully navigated through {len(visited_projects)} unique projects")
            print(f"Total tasks viewed: {total_tasks_viewed}")
            print("\nProjects visited:")
            for proj_name in visited_projects:
                print(f"  - {proj_name}")
            input("\nPress Enter to close browser...")
            
        except Exception as e:
            print(f"\nError during testing: {str(e)}")
            import traceback
            traceback.print_exc()
            input("\nPress Enter to close browser...")
        
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(test_selectors())