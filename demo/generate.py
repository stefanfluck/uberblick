"""Writes demo/tasks.json: invented projects and tasks for trying out Uberblick.

    python demo/generate.py

All dates are relative to the day you run it, so run it again whenever Today or the suggestions look outdated.
This replaces every change made in the demo file. Your own tasks are in another folder and are not touched.
"""
import hashlib, json, pathlib
from datetime import date, datetime, time, timedelta, timezone

TODAY = date.today()
day = lambda n: (TODAY + timedelta(days=n)).isoformat()
stamp = lambda n, hour=10, minute=0: datetime.combine(TODAY + timedelta(days=n), time(hour, minute)).astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
uid = lambda *parts: hashlib.sha256('|'.join(map(str, parts)).encode()).hexdigest()[:12]

data = {'app': 'tasks-html', 'version': 11, 'updated': stamp(0), 'profile': {'name': 'Anna Muster', 'avatar': '', 'todayColor': 'none', 'importantColor': 'none', 'nextColor': 'none', 'plannedColor': 'none', 'waitingColor': 'none'}, 'lists': [], 'tasks': []}


def new_list(name, emoji, color, tasks, list_id=None):
    """list_id 'inbox' is the fixed list New tasks."""
    inbox, list_id = list_id == 'inbox', list_id or uid('list', name)
    data['lists'].append({'id': list_id, 'name': name, 'emoji': emoji, 'color': color, 'review': name != 'Private', 'order': -1 if inbox else len(data['lists'])})
    for order, task in enumerate(tasks):
        data['tasks'].append({**task, 'listId': list_id, 'id': uid(name, order, task['title']), 'order': order,
                              'steps': [{**s, 'id': uid(name, order, i, s['title'])} for i, s in enumerate(task['steps'])]})


def step(title, done=False, due=None):
    return {'title': title, 'done': done, 'doneAt': stamp(-1 - len(title) % 12) if done else None, 'due': None if due is None else day(due)}


def task(title, due=None, status='open', star=False, next=False, today=None, remind=None, repeat=None, notes='', steps=(), done=None, created=-20):
    """due, today, done, created: days from today. today: the day it was put in Today. remind: (days, 'HH:MM')."""
    return {'id': '', 'listId': '', 'title': title, 'done': done is not None, 'doneAt': None if done is None else stamp(done, 8),
            'status': status, 'important': star, 'next': next, 'due': None if due is None else day(due),
            'todayOn': None if today is None else day(today), 'todayOrder': None,
            'remind': f'{day(remind[0])}T{remind[1]}' if remind else None, 'reminded': bool(remind and remind[0] <= 0), 'remindSeen': False,
            'repeat': repeat, 'notes': notes, 'steps': [s if isinstance(s, dict) else step(s) for s in steps], 'created': stamp(created), 'order': 0}


new_list('Website relaunch', '🚀', 'blue', [
    task('Review the new navigation with the team', due=0, status='progress', star=True, next=True,
         steps=[step('Collect feedback from support', True), step('Compare with usage statistics', True), step('Decide on the main menu', due=0), step('Update the sitemap', due=3)],
         notes='Open question: do we keep the "News" section on the start page?\nMeeting room 2.14 is booked.'),
    task('Write texts for the contact page', due=-2, status='progress'),
    task('Get three quotes for hosting', due=5, status='waiting', notes='Two quotes received, the third is promised for next week.', steps=[step('Provider A', True), step('Provider B', True), 'Provider C']),
    task('Check all forms for accessibility', due=9, next=True, steps=['Keyboard only', 'Screen reader', 'Color contrast', 'Error messages']),
    task('Choose pictures for the start page', today=-1),
    task('Set up redirects from the old addresses', due=16, steps=['Export the list of old pages', 'Match with the new pages', 'Test a sample of 50']),
    task('Agree on the launch date with communications', status='waiting', star=True),
    task('Plan training for editors', due=24),
    task('Delete unused documents from the old site'),
    task('Create test accounts', done=0),
    *[task(t, done=-d) for d, t in enumerate(['Kick-off meeting', 'Collect requirements', 'Interview five users', 'Summarize the interviews', 'Draft the page structure', 'Compare three systems',
        'Decide on the system', 'Request the test environment', 'Set up the test environment', 'Define user roles', 'Create a style guide', 'Select fonts', 'Design the start page',
        'Design the article page', 'Feedback round 1', 'Feedback round 2', 'Import sample content', 'Check loading times', 'Fix broken links', 'Update the privacy notice',
        'Inform the project board', 'Approve the budget', 'Order licenses'], start=1)],
])

new_list('Office move', '📦', 'orange', [
    task('Confirm the moving date with the company', due=0, next=True, remind=(0, '08:30')),
    task('Order new desks and chairs', due=-4, status='waiting', star=True, notes='Delivery is delayed. Supplier calls back.'),
    task('Draw the seating plan', due=2, status='progress', steps=[step('List all teams and sizes', True), step('First draft', True), step('Discuss with team leads', due=1), 'Publish the final plan']),
    task('Label all boxes and shelves', due=12),
    task('Clear out the archive', today=-3, steps=['Check retention periods', 'Order a shredding container', 'Scan the project folders']),
    task('Report the new address to suppliers, partners and authorities, and update it in every template, email signature and directory', due=20),
    task('Test the network in the new building', due=13, remind=(12, '09:00')),
    task('Return the old keys', due=31),
    task('Measure the meeting rooms', done=0),
    task('Inform all employees', done=-2), task('Compare three moving companies', done=-6), task('Terminate the old lease', done=-15, star=True),
])

new_list('Annual report', '📊', 'green', [
    task('Collect figures from all departments', due=-1, status='waiting', star=True, steps=[step('Finance', True), step('HR', True), step('Operations', due=-1), step('IT', due=4)]),
    task('Write the introduction', due=6, next=True, today=0),
    task('Create charts for chapter 3', due=8, status='progress', steps=['Costs per year', 'Staff', 'Projects']),
    task('Check last year\'s numbers in table 4', today=-6, notes='The total in column C does not match the sum.'),
    task('Proofreading', due=21), task('Send to the printer', due=28, star=True),
    task('Monthly figures for management', due=10, repeat='monthly', steps=['Export', 'Check', 'Send']),
    task('Agree on the table of contents', done=-1), task('Set the schedule', done=-9),
])

new_list('Data migration', '', 'violet', [
    task('Compare row counts of old and new tables', due=1, status='progress', next=True, notes='SELECT COUNT(*) FROM measurements WHERE year >= 2020 AND status <> "deleted";'),
    task('Map the old field names to the new ones', due=3, status='progress', steps=[step('Customers', True), step('Orders', True), step('Products'), step('Invoices')]),
    task('Clean up duplicate records', due=7), task('Write a rollback plan', due=4, star=True),
    task('Get approval for the maintenance window', due=-3, status='waiting', next=True),
    task('Test run with a full copy', due=11, steps=['Create the copy', 'Run the import', 'Measure the duration', 'Check 20 records by hand']),
    task('Check special characters: ä ö ü é ç ß & < > "quotes"'),
    task('Switch off the old system', due=45), task('Back up the old database', done=0, star=True), task('Request access rights', done=-4),
])

new_list('Team and routine', '👥', 'teal', [
    task('Prepare the team meeting', due=0, repeat='weekly', steps=['Collect topics', 'Send the agenda']),
    task('Submit the time sheet', due=1, repeat='weekly', remind=(1, '16:00')),
    task('Plan the summer event', today=-2, steps=['Find a date', 'Ask for ideas', 'Reserve a place']),
    task('Prepare the performance review with Max Beispiel', due=5, star=True),
    task('Order coffee', due=-1), task('Update the vacation calendar', next=True), task('Read the article on project planning', today=-12),
    task('Book a room for the workshop', done=0), task('Welcome the new colleague', done=-3),
])

new_list('Private', '🏠', 'pink', [
    task('Renew the passport', due=14, next=True, steps=['Make an appointment', 'New photo']),
    task('Book a dentist appointment', today=-1), task('Pay the electricity bill', due=2, repeat='monthly'),
    task('Find a birthday present', due=6, star=True), task('Repair the bicycle'), task('Return the library books', done=0),
])

new_list('Ideas', '', 'amber', [])

new_list('New tasks', '', 'none', [
    task('Ask Max Beispiel about the missing invoice', today=0, created=0),
    task('Look for a course on writing formulas', created=-1),
    task('Idea: shorter weekly meeting', created=-3),
], 'inbox')

out = pathlib.Path(__file__).with_name('tasks.json')
out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8', newline='\n')
print(f"{out}: {len(data['lists'])} lists, {len(data['tasks'])} tasks")
