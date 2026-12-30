# UI Contract: Accounts and Login

Follows `docs/design/DESIGN.md`. Uses the existing `Field`, `Button`, and `StatusMessage` components.

## Signed-out pages

All four share one centered column on white, up to 400px wide, with 16px side space at 375px. No navigation bar and no private content.

| Page | Contents |
| --- | --- |
| `#login` | Heading **Dorood**. Line **For the days after a layoff.** Email, Password, **Log in**. Links **Create an account** and **Forgot password?** |
| `#signup` | Heading **Create an account**. Email, Password with the hint "At least 12 characters", **Create account**. Link **Log in** |
| `#reset` | Email on: Email and **Send reset link**. Email off: the reset command in a copyable block, with "Run this on the computer where Dorood is running." With a link token: New password and **Change password** |
| `#confirm` | Password and **Confirm account** |

## Behavior

- Before it knows who is signed in, the app shows only the existing loading message.
- A signed-out visit to any section goes to `#login`. After login the person lands on the section they asked for, including `#calendar?event=...`. An unknown address goes to `#profile`.
- A signed-in visit to `#login` or `#signup` goes to `#profile`.
- When any request gets `401`, the page clears and login shows "You were signed out. Log in to continue."
- After logout, login shows no message, and Back does not show private data. A page restored by the browser checks the session again before showing anything.
- Signing in as a different person rebuilds every section. Nothing from the earlier account stays on screen.
- Buttons are disabled while a request is in progress. The email stays filled in after an error, and the password is cleared.

## Navigation bar

- At 1024px and wider: **Log out** is the one near-black button on the right.
- Below 1024px, where all the links do not fit: **Log out** is the last item in the menu.
- The signed-in email is shown next to **Log out** when there is room, and in the menu on small screens.

## Accessibility

- Every field has a visible label. Email uses `autocomplete="username"`, and passwords use `current-password` or `new-password`, so password managers work.
- Errors use the existing alert role and are linked to the form. Focus moves to the message after a failed attempt.
- The page heading gets focus when the page changes. Enter submits the form.
- Text contrast is at least 4.5:1. Secondary text uses a gray that passes, because `#8A8F98` on white does not.
- Everything works at 375px and 1440px without sideways scrolling.
