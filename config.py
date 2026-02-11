# Fieldwire Scraper Configuration
# Adjust these selectors based on Fieldwire's actual HTML structure

SELECTORS = {
    # Login page
    'email_input': '[data-e2e="login-page-email-input"]',
    'password_input': '[data-e2e="login-page-password-input"]',
    'continue_button': '[data-text="Continue"]',
    'login_button': '[data-e2e="login-page-confirm-login-button-button"]',
    'login_success': '[data-e2e*="project-card"]',
    
    # Projects page
    'projects_url': 'https://app.fieldwire.com/index/projects',
    'project_links': '[data-e2e*="project-card-name"]',
    
    # Tasks page
    'tasks_tab': '[data-e2e="project-sidebar-tasks-tab"]',
    'all_tasks_button': 'a.pointer.team-wrapper:has-text("All tasks")',
    'task_links': 'div.task-item.move',
    'task_close_button': 'div.close-modal[data-e2e="task-edit-dismiss"]',
    
    # Activity section
    'activity_section': '.activity, [class*="activity"], section:has-text("Activity")',
    'image_containers': '.activity img, [class*="activity"] img, .attachment img, [class*="photo"] img',
    'download_button': 'button:has-text("Download"), [title*="Download"], .download-btn, [class*="download"]',
    
    # Metadata extraction
    'date_element': '[class*="date"], [class*="time"], time',
    'uploader_element': '[class*="user"], [class*="author"], [class*="uploader"]',
    'description_element': '[class*="description"], [class*="caption"], p',

    
}

# Timing configuration (in seconds)
TIMING = {
    'after_login': 1,
    'after_task_click': 2,
    'after_hover': 0.5,
    'between_downloads': 0.5,
    'page_load_timeout': 30000,  # milliseconds
}

# Download configuration
DOWNLOAD = {
    'headless': False,  # Set to True to run in background
    'viewport_width': 1920,
    'viewport_height': 1080,
}
