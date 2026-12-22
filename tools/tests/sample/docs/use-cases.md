# Use cases

## UC-001: Borrow a book

- **Primary actor:** Member
- **Covers:** US-001, REQ-001

**Main flow**
1. The member asks to borrow a book.
2. The system records the loan.

**Error flows**
- E1 (at step 1): book already lent -> the system refuses and names the due date

**Data touched:** book (R), loan (C)

## UC-002: List my loans

- **Primary actor:** Member
- **Covers:** US-002, REQ-002

**Main flow**
1. The member asks for their loans.
2. The system lists every open loan.

**Error flows**
- E1 (at step 1): unknown member -> the system shows "not found"

**Data touched:** member (R), loan (R)
