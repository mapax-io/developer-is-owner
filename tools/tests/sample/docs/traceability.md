# Traceability matrix

| REQ | US | UC | Entities | Sequence | Methods | Tests | Commits |
| --- | --- | --- | --- | --- | --- | --- | --- |
| REQ-001 | US-001 | UC-001 | book, loan | UC-001.md | Router.borrow, ILoanService.borrow, IBookRepository.get, ILoanRepository.add, LoanServiceFactory.create | test_Router_borrow__normal, test_ILoanService_borrow__normal, test_ILoanService_borrow__already_lent, test_get__normal, test_add__normal, test_create__normal | #3, #5 |
| REQ-002 | US-002 | UC-002 | member, loan | UC-002.md | Router.list_loans, ILoanService.list_loans, IMemberRepository.get, ILoanRepository.list_open | test_Router_list_loans__normal, test_ILoanService_list_loans__normal, test_get__not_found, test_list_open__normal | #4, #6 |
