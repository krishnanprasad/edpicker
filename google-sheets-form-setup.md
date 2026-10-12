# Connect the contact form to Google Sheets

The contact form (on `about.html`) can save every enquiry straight into a Google Sheet —
free, no backend, works fine on Hostinger static hosting. It uses a **Google Apps Script
Web App** as the bridge.

## One-time setup (about 5 minutes)

1. Go to [sheets.new](https://sheets.new) and create a Google Sheet. Name it e.g. "EdPicker Enquiries".
2. In that sheet, open **Extensions → Apps Script**.
3. Delete any sample code, paste the script below, and click the **Save** (disk) icon.
4. Click **Deploy → New deployment**.
   - Click the gear ⚙ next to "Select type" → choose **Web app**.
   - **Description:** anything (e.g. "Form endpoint").
   - **Execute as:** Me.
   - **Who has access:** **Anyone**.
   - Click **Deploy**, then **Authorize access** and allow the permissions (it's your own script).
5. Copy the **Web app URL** it gives you (looks like `https://script.google.com/macros/s/AKfy.../exec`).
6. Open `script.js` in this project and paste that URL between the quotes:
   ```js
   const GOOGLE_SHEETS_ENDPOINT = "https://script.google.com/macros/s/AKfy.../exec";
   ```
7. Re-upload `script.js` to Hostinger. Done — submissions now land in the sheet.

> Tip: if you ever change the Apps Script code, do **Deploy → Manage deployments → Edit →
> Version: New version** so the live URL picks up your changes.

## The Apps Script code

```javascript
function doPost(e) {
  var lock = LockService.getScriptLock();
  try {
    lock.waitLock(20000);

    var ss = SpreadsheetApp.getActiveSpreadsheet();
    var sheet = ss.getSheetByName('Enquiries');
    if (!sheet) {
      sheet = ss.insertSheet('Enquiries');
      sheet.appendRow(['Timestamp', 'Name', 'School', 'Email', 'Phone', 'Interest', 'Message']);
    }

    var p = e.parameter;
    sheet.appendRow([
      new Date(),
      p.name || '',
      p.organisation || '',
      p.email || '',
      p.phone || '',
      p.interest || '',
      p.message || ''
    ]);

    return ContentService
      .createTextOutput(JSON.stringify({ result: 'success' }))
      .setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    return ContentService
      .createTextOutput(JSON.stringify({ result: 'error', error: err.toString() }))
      .setMimeType(ContentService.MimeType.JSON);
  } finally {
    lock.releaseLock();
  }
}
```

## Optional: get an email every time someone submits

Add this inside `doPost`, just before the `return` line:

```javascript
MailApp.sendEmail(
  'hi@edpicker.com',
  'New EdPicker enquiry: ' + (p.interest || 'General'),
  'Name: ' + p.name + '\nSchool: ' + p.organisation + '\nEmail: ' + p.email +
  '\nPhone: ' + p.phone + '\nInterest: ' + p.interest + '\n\nMessage:\n' + p.message
);
```

## How the form fields map to columns

| Form field name | Sheet column |
|-----------------|--------------|
| `name`          | Name         |
| `organisation`  | School       |
| `email`         | Email        |
| `phone`         | Phone        |
| `interest`      | Interest     |
| `message`       | Message      |

## Notes
- The browser sends the data with `mode: "no-cors"`, so the page can't read the response —
  that's normal and the row is still written. The form shows a success message either way.
- If `GOOGLE_SHEETS_ENDPOINT` is left blank, the form falls back to Formspree (if set) or
  opens the visitor's email app addressed to hi@edpicker.com.
