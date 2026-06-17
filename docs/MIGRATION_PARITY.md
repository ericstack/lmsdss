# Legacy `action.php` → Django REST API Parity Checklist

Maps every distinct operation in the legacy PHP router (`legacy/core/action.php`, ~89
action handlers) to its replacement in the new Django + DRF API, with status.

**Legend:** ✅ done · 🟡 partial / needs wiring · ⬜ not yet built · ➖ obsolete (not migrating)

DRF gives most CRUD/list/fetch operations for free via ViewSets, so the legacy
"Fetch X / Load X / X (full table)" actions collapse into standard REST routes:
- list → `GET /api/<resource>/?search=&page=&page_size=`
- fetch one → `GET /api/<resource>/{id}/`
- create → `POST /api/<resource>/`
- edit → `PATCH /api/<resource>/{id}/`
- delete → `DELETE /api/<resource>/{id}/`

---

## Books & catalog
| Legacy action(s) | New endpoint | Status |
|---|---|---|
| `Book`, `Load Books`, `bookIndex` | `GET /api/books/` | ✅ |
| `Fetch Book Data`, `Fetch Data` | `GET /api/books/{id}/` | ✅ |
| `addBook` | `POST /api/books/` | ✅ (UI form ✅) |
| `Edit` | `PATCH /api/books/{id}/` | ✅ (UI form ✅) |
| `Delete Book` | `DELETE /api/books/{id}/` | ✅ (UI ✅) |
| `Author`, `Fetch Author Data` | `GET /api/authors/[{id}/]` | ✅ |
| `addAuthor`, `Edit Author`, `Delete Author` | `POST/PATCH/DELETE /api/authors/` | ✅ (UI: 🟡 via book form only) |
| `Catalogoue`, `Fetch Catalogue Data` | `GET /api/catalogues/` | ✅ |
| `addCatalogue`, `Edit Catalogue`, `Delete Catalogue` | `POST/PATCH/DELETE /api/catalogues/` | ✅ (UI ⬜) |
| publishers (implicit) | `/api/publishers/` | ✅ (UI ⬜) |
| `vin`, `author num`, `catalogue num` (ID generation) | — server assigns PKs; drop random-ID scheme | ➖ |
| `BookNo`, `BookSL` (book-no dropdown/lookup) | `GET /api/books/?search=` | ✅ |

## Students
| Legacy action(s) | New endpoint | Status |
|---|---|---|
| `Students`, `studentIndex`, `studentReport` | `GET /api/students/?search=&department=&course=` | ✅ |
| `Fetch Student Data` | `GET /api/students/{id}/` | ✅ |
| `addStudent` | `POST /api/students/` | ✅ (UI form ✅) |
| `Edit Student` | `PATCH /api/students/{id}/` | ✅ (UI form ✅) |
| `Delete Student` | `DELETE /api/students/{id}/` | ✅ (UI ✅) |

## Faculty & users
| Legacy action(s) | New endpoint | Status |
|---|---|---|
| `Faculty`, `facultyindex`, `Fetch Faculty Data` | `GET /api/faculty/` | ✅ |
| `addFaculty` (+ auto user) | `POST /api/faculty/` | ✅ (auto-user signal ✅) |
| `Edit Faculty` | `PATCH /api/faculty/{id}/` | ✅ (UI ⬜) |
| `Users`, `userIndex`, `Fetch User Data` | `GET /api/users/` | ✅ |
| `addUser`, `Insert` | `POST /api/users/` | ✅ (UI ⬜) |

## Departments & courses (dropdowns)
| Legacy action(s) | New endpoint | Status |
|---|---|---|
| `Department` | `GET /api/departments/` | ✅ |
| `Course` (filtered by dept) | `GET /api/courses/?department=` | ✅ |
| `Course Year` (numYear logic) | derive client-side from `course.num_year` | 🟡 |

## Borrowing / circulation
| Legacy action(s) | New endpoint | Status |
|---|---|---|
| `Issue Book`, `bookIssuedIndex`, `BookIssueReport` | `GET /api/borrowings/` | ✅ |
| `IssueList`, `BookSL2` | `GET /api/borrowings/?search=` | ✅ |
| `addIssueBook` (multi-book issue + copy decrement) | `POST /api/borrowings/` (nested items + availability check) | ✅ (UI: Issue Books form ✅) |
| `returnBook`, `ReturnInfo` | `POST /api/borrowings/{id}/return_book/` | ✅ |
| `Book_Reserve`, `Reserve Book` | `POST /api/borrowings/reserve/` (activity=reserved) | ✅ |
| `ReserveDel`, `DeleteReverse` | `DELETE /api/borrowings/{id}/` | ✅ |
| `Time Over` (overdue check) | `GET /api/dss/summary/` (overdue count) | ✅ |

## Book requests
| Legacy action(s) | New endpoint | Status |
|---|---|---|
| `Book Request`, `BookRequestReport`, `Fetch Request Data` | `GET /api/book-requests/` | ✅ |
| `addRequest` (+ notification) | `POST /api/book-requests/` | ✅ (notification signal ✅) |
| `Edit Request` | `PATCH /api/book-requests/{id}/` | ✅ (UI ⬜) |
| `approveRequest` | `PATCH /api/book-requests/{id}/ {status:1}` | ✅ |

## Announcements, feedback, notifications
| Legacy action(s) | New endpoint | Status |
|---|---|---|
| `Announcements`, `announcementIndex`, `Bulliten`, `Fetch Announcement Data` | `GET /api/announcements/` | ✅ |
| `addAnnouncement`, `Edit Announcement` | `POST/PATCH /api/announcements/` | ✅ (UI ⬜) |
| `addFeedBack` (+ notification) | `POST /api/feedback/` | ✅ (notification signal ✅) |
| `RequestNotification`, `FeedBackNotification`, `PanelNotification` | `GET /api/notifications/?kind=&seen=` | ✅ |
| mark-notification-read (`view`) | `PATCH /api/notifications/{id}/ {seen:true}` | ✅ |

## Auth & logging
| Legacy action(s) | New endpoint | Status |
|---|---|---|
| `Login` (md5, auth-bypass) | `POST /api/auth/login/` (JWT, server-side) | ✅ |
| token refresh (new) | `POST /api/auth/refresh/` | ✅ |
| `Tapin`, `userLogs` | `GET /api/logs/?search=` | ✅ |

## Reports / counts / DSS
| Legacy action(s) | New endpoint | Status |
|---|---|---|
| `Total Books`, `Total Student`, `Total Borrow Books`, `Total Return Books` | `GET /api/dss/summary/` | ✅ |
| `bookReport`, `studentReport`, `BookIssueReport`, `BookRequestReport` | filtered list endpoints (`?from_date=&to_date=&status=`) | ✅ |
| usage trends (new) | `GET /api/dss/popular-books/` | ✅ |
| acquisition recommendations (new) | `GET /api/dss/recommendations/` | ✅ |

## Search
| Legacy action(s) | New endpoint | Status |
|---|---|---|
| `Search` (author/publisher/bookNo typeahead) | `GET /api/{authors,publishers,books}/?search=` | ✅ |
| `Search2` (book title search) | `GET /api/books/?search=` | ✅ |

## Messaging templates & maintenance config
| Legacy action(s) | New endpoint | Status |
|---|---|---|
| `Message Info`, `Message Update Select`, `Message Editing` | `/api/message-templates/[{doc_id}/]` CRUD | ✅ |
| `Maintenance`, `Maintenace_Edit`, `Checkdates` | `GET/PUT /api/settings/maintenance/` (singleton) | ✅ |
| `Generate`, `Request` (random passcodes/req numbers) | server-side default/UUID | ➖ |
| SMS sending (`legacy/core/sms.php`) | `apps/engagement/sms.py` + `send_overdue_notices` cmd | ✅ (Celery wiring optional) |

---

## Summary
- **Core CRUD for books, students, faculty, users, authors, catalogues, requests,
  announcements, feedback, notifications, borrowings, logs** — ✅ API done; books &
  students also have full create/edit/delete UI.
- **Remaining backend work (🟡/⬜):**
  1. ~~`addIssueBook` nested write~~ — ✅ done (`IssueSerializer`: writable nested
     create with per-title availability validation and auto `borrow_no`).
  2. ~~Reserve / reserve-delete actions~~ — ✅ done (`POST /api/borrowings/reserve/`
     + standard `DELETE` to cancel).
  3. ~~Signals: notification on new request/feedback, auto-user on faculty create~~ — ✅ done.
  4. ~~Date-range filter params for the `*Report` actions~~ — ✅ done
     (`?from_date=&to_date=` on books, borrowings, book-requests).
  5. ~~Expose `MessageTemplate` viewset; add `MaintenanceSetting` model + endpoint~~ — ✅ done.
  6. ~~SMS against a provider (iTexMo)~~ — ✅ done: pluggable `send_sms` (console/http
     backends, key from env) + `send_overdue_notices` management command. Wrap in a
     Celery/RQ task + scheduler for production async sending.

**All backend parity items are now complete**, and the React UI now has full
create/edit/delete for every primary resource: books, students, **authors,
catalogues, publishers, faculty, users, announcements** (via the generic
`CrudResource` + `ResourceForm`). Remaining work is optional polish: wrapping SMS
sends in a real task queue (Celery/RQ + scheduler).
- **Obsolete (➖):** random ID/passcode generators (`vin`, `author num`,
  `catalogue num`, `Generate`, `Request`) — replaced by DB-assigned PKs / UUID defaults.
- **Frontend forms still to add (⬜):** authors, catalogues, publishers, faculty,
  users, announcements, requests. The config-driven `ResourceForm` makes each a
  ~30-line page (see `Books.jsx` / `Students.jsx`).
