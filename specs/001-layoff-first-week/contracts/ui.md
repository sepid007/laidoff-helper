# UI Contract: Layoff First Week

One local page at `http://127.0.0.1:5173`. Three sections appear together: Profile, Termination files, and First-week checklist.

## Profile

- Shows fields for name, last employer, last day of work, contact information, and notes
- Name is required
- Save stores the profile and then redisplays the saved values
- A blank name shows a clear error and does not save
- Reloading the page shows the previously saved profile

## Termination files

- Hidden until a profile with a name is saved
- If no profile exists, the page asks the user to save a profile first
- File picker plus upload action
- Lists each uploaded file by original name
- Opening a listed file retrieves that same file
- The user can delete an uploaded file; it then disappears from the list and cannot be retrieved
- Empty, unreadable, oversized, or unsupported files show a clear error and are not added
- Two files with the same original name both remain listed
- Reloading the page keeps previously uploaded files

## First-week checklist

- Hidden until a profile with a name is saved
- If no profile exists, the page asks the user to save a profile first
- On first visit, shows these not-done tasks:
  - Create an EDD account
  - Sign the paperwork
  - Start creating a new resume
- User can type a task name and add it
- Blank task names show a clear error
- Selecting a not-done task marks it done
- Done tasks are visually distinct from not-done tasks
- Selecting a done task leaves it done
- Undo returns a done task to not done
- Custom tasks can be removed
- Default tasks cannot be removed
- Reloading the page keeps tasks and done statuses

## Shared behavior

- Errors appear next to the relevant section
- The page remains usable if one section is empty
- No login screen: this is a private local helper for one person
