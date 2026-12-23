# UI Contract: Checklist Datagrid

The first-week checklist on `http://127.0.0.1:5173` is a datagrid. Profile and termination-file sections stay as they are.

## Availability

- The datagrid is hidden until a profile with a name is saved.
- If no profile exists, the page still asks the user to save a profile first.

## Datagrid

- The checklist is an HTML table with column headings **Task**, **Status**, and **Actions**.
- The first body row is the entry row.
- Task rows follow in saved order.
- There is no add-task form outside the table.

## Entry row

- The Task cell contains a text input labeled for a new task, with placeholder text such as "Add a task and press Enter".
- The Status cell shows **Not started** as the status a new task will receive. It is not a control.
- The Actions cell is empty.
- Pressing Enter with a usable name adds that task.
- After success, the input is cleared and keeps focus.
- Enter with a blank or whitespace-only name adds nothing and shows `Task name is required`.
- While an add is in progress, another Enter does not send a second add.
- If the add fails, the typed name stays in the input and an error says the task could not be added.

## Task rows

- The Task cell shows the task title as text. It cannot be edited, and clicking it does not change status.
- The Status cell is a select whose visible choices are **Not started**, **In progress**, and **Done**.
- Choosing a status saves that status for the row.
- If the status save fails, the select returns to the last saved status and an error says the status could not be updated.
- A done task is visually distinct and remains readable.
- A custom task's Actions cell has a **Remove** button.
- A default task's Actions cell has no Remove button.

## Feedback

- Errors and short confirmations appear with the checklist section.
- After reload, the same tasks, order, and statuses are shown.
