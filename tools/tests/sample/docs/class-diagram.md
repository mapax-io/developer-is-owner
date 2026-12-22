# Class diagram

## Extracted classes

| Class | Kind | Source | Justification (developer) |
| --- | --- | --- | --- |
| Router | Class | UC-001, UC-002 participant Router | not needed |
| ILoanService | Interface | UC-001, UC-002 participant ILoanService | not needed |
| IBookRepository | Interface | UC-001 participant IBookRepository | not needed |
| IMemberRepository | Interface | UC-002 participant IMemberRepository | not needed |
| ILoanRepository | Interface | UC-001, UC-002 participant ILoanRepository | not needed |
| LoanRequest | DTO | UC-001 steps 1, 2 | not needed |
| Book, Loan, Member | Data model | Data design | Stored records the use cases read and write |
| LoanService | Implementation | Module structure | The interface needs one working implementation |
| LoanServiceFactory | Factory | Module structure | Lets the implementation be swapped without changing its callers |

## Extracted relations

| From class | Relation | To class | Source |
| --- | --- | --- | --- |
| Router | uses | ILoanService | UC-001 step 2 |
| LoanService | uses | IBookRepository, IMemberRepository, ILoanRepository | UC-001 steps 3, 7; UC-002 step 3 |
| LoanService | realizes | ILoanService | Module structure |
| LoanServiceFactory | creates | ILoanService | Module structure |

## Method trace

| Method | Raises | From |
| --- | --- | --- |
| Router.borrow(request: LoanRequest) -> Loan | 409 | UC-001 step 1 |
| Router.list_loans(member_id: str) -> list[Loan] | 404 | UC-002 step 1 |
| ILoanService.borrow(request: LoanRequest) -> Loan | AlreadyLentError | UC-001 step 2 |
| ILoanService.list_loans(member_id: str) -> list[Loan] | NotFoundError | UC-002 step 2 |
| IBookRepository.get(id: str) -> Book | none | UC-001 step 3 |
| IMemberRepository.get(id: str) -> Member | NotFoundError | UC-002 step 3 |
| ILoanRepository.add(loan: Loan) -> Loan | none | UC-001 step 7 |
| ILoanRepository.list_open(member_id: str) -> list[Loan] | none | UC-002 step 8 |
| LoanServiceFactory.create() -> ILoanService | none | Module structure |
