import json
import os

filepath = '/Users/nestorariascataldi/Projects/controlZapas/.agents/nestorbot/team/tasks.json'
archive_path = '/Users/nestorariascataldi/Projects/controlZapas/.agents/nestorbot/team/tasks_archive.json'

with open(filepath, 'r') as f:
    data = json.load(f)

tasks = data.get('tasks', [])
members = data.get('members', [])

# Separate tasks
completed_tasks = [t for t in tasks if t['status'] == 'COMPLETED']
active_tasks = [t for t in tasks if t['status'] != 'COMPLETED']

# Sort completed tasks by updated_at (or created_at if updated_at is missing)
def get_time(t):
    return t.get('updated_at') or t.get('created_at') or ""

completed_tasks.sort(key=get_time, reverse=True)

# 5 most recent to keep
to_keep_completed = completed_tasks[:5]
to_archive_completed = completed_tasks[5:]

new_tasks_list = active_tasks + to_keep_completed
new_tasks_list.sort(key=lambda x: x['id'])

archive_tasks_list = to_archive_completed
archive_tasks_list.sort(key=lambda x: x['id'])

# Prepare new files
new_data = {
    "tasks": new_tasks_list,
    "members": members
}

if os.path.exists(archive_path):
    with open(archive_path, 'r') as f:
        old_archive_data = json.load(f)
        total_archive_tasks = old_archive_data.get('tasks', []) + archive_tasks_list
        # Deduplicate by ID
        seen_ids = set()
        dedup_archive = []
        for t in total_archive_tasks:
            if t['id'] not in seen_ids:
                dedup_archive.append(t)
                seen_ids.add(t['id'])
        archive_data = {
            "tasks": dedup_archive,
            "members": members
        }
else:
    archive_data = {
        "tasks": archive_tasks_list,
        "members": members
    }

# Write files
with open(filepath, 'w') as f:
    json.dump(new_data, f, indent=2)

with open(archive_path, 'w') as f:
    json.dump(archive_data, f, indent=2)

print(f"Archived {len(archive_tasks_list)} tasks.")
print(f"Retained {len(new_tasks_list)} tasks in tasks.json.")