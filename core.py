import webbrowser
from storage import save_data


def clean_urls(urls):
    return [u.strip() for u in urls if u.strip()]


def add_workflow(workflows, name, urls):
    name = name.strip()

    if not name:
        return workflows, "Name cannot be empty."

    if name in workflows:
        return workflows, "Workflow already exists."

    workflows[name] = clean_urls(urls)
    save_data(workflows)

    return workflows, "Workflow added successfully."


def delete_workflow(workflows, name):
    if name not in workflows:
        return workflows, "Workflow not found."

    del workflows[name]
    save_data(workflows)

    return workflows, "Deleted successfully."


def launch_workflow(workflows, name):
    if name not in workflows:
        return workflows, "Workflow not found."

    for url in workflows[name]:
        webbrowser.open(url)

    return workflows, "Workflow launched."


def edit_workflow(workflows, old_name, new_name, new_urls):
    new_name = new_name.strip()

    if old_name not in workflows:
        return workflows, "Workflow not found."

    if not new_name:
        return workflows, "Name cannot be empty."

    if new_name != old_name and new_name in workflows:
        return workflows, "Name already exists."

    urls = clean_urls(new_urls)

    if new_name != old_name:
        workflows[new_name] = workflows.pop(old_name)

    workflows[new_name] = urls
    save_data(workflows)

    return workflows, "Workflow updated."


def search_workflows(workflows, keyword):
    keyword = keyword.lower()
    results = set()

    for name, urls in workflows.items():
        if keyword in name.lower():
            results.add((name, None))

        for url in urls:
            if keyword in url.lower():
                results.add((name, url))

    return list(results)