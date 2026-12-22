# Data design

## Entity specs

### book

Classification: public · Access policy: everyone reads

### loan

Classification: confidential · Access policy: the member and librarians

### member

Classification: PII · Access policy: the member and librarians

## CRUD matrix

| Use case | book | loan | member |
| --- | --- | --- | --- |
| UC-001 | R | C | |
| UC-002 | | R | R |
