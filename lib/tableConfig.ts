import type { TableConfig, TableName } from "./types";

export const TABLES: TableConfig[] = [
  {
    name: "authors",
    title: "Authors",
    singular: "author",
    description: "Writers in the catalogue. Books reference an author.",
    columns: [
      { key: "name", label: "Name" },
      { key: "nationality", label: "Nationality" },
      { key: "birth_year", label: "Born" },
    ],
    fields: [
      { key: "name", label: "Name", type: "text", required: true, placeholder: "e.g. George Orwell" },
      { key: "nationality", label: "Nationality", type: "text", placeholder: "e.g. British" },
      { key: "birth_year", label: "Birth year", type: "number", placeholder: "1903" },
    ],
  },
  {
    name: "books",
    title: "Books",
    singular: "book",
    description: "Catalogue items with an author and a number of copies.",
    columns: [
      { key: "title", label: "Title" },
      { key: "author_id", label: "Author", relation: "authors", optionLabel: "name" },
      { key: "isbn", label: "ISBN" },
      { key: "published_year", label: "Year" },
      { key: "copies_available", label: "Copies" },
    ],
    fields: [
      { key: "title", label: "Title", type: "text", required: true, placeholder: "e.g. 1984" },
      { key: "author_id", label: "Author", type: "relation", relation: "authors", optionLabel: "name", required: true },
      { key: "isbn", label: "ISBN", type: "text", placeholder: "978-..." },
      { key: "published_year", label: "Published year", type: "number", placeholder: "1949" },
      { key: "genre", label: "Genre", type: "text", placeholder: "e.g. Dystopia" },
      { key: "copies_available", label: "Copies available", type: "number", placeholder: "0" },
    ],
  },
  {
    name: "members",
    title: "Members",
    singular: "member",
    description: "People registered to borrow books.",
    columns: [
      { key: "full_name", label: "Name" },
      { key: "email", label: "Email" },
      { key: "phone", label: "Phone" },
      { key: "joined_on", label: "Joined", date: true },
    ],
    fields: [
      { key: "full_name", label: "Full name", type: "text", required: true, placeholder: "e.g. Ana Silva" },
      { key: "email", label: "Email", type: "text", required: true, placeholder: "name@example.com" },
      { key: "phone", label: "Phone", type: "text", placeholder: "+55 11 90000-0000" },
      { key: "joined_on", label: "Joined on", type: "date" },
    ],
  },
  {
    name: "loans",
    title: "Loans",
    singular: "loan",
    description: "Borrowing records connecting books and members.",
    columns: [
      { key: "book_id", label: "Book", relation: "books", optionLabel: "title" },
      { key: "member_id", label: "Member", relation: "members", optionLabel: "full_name" },
      { key: "borrowed_on", label: "Borrowed", date: true },
      { key: "due_on", label: "Due", date: true },
      { key: "returned_on", label: "Returned", date: true },
      { key: "status", label: "Status" },
    ],
    fields: [
      { key: "book_id", label: "Book", type: "relation", relation: "books", optionLabel: "title", required: true },
      { key: "member_id", label: "Member", type: "relation", relation: "members", optionLabel: "full_name", required: true },
      { key: "borrowed_on", label: "Borrowed on", type: "date" },
      { key: "due_on", label: "Due on", type: "date", required: true },
      { key: "returned_on", label: "Returned on", type: "date" },
      {
        key: "status",
        label: "Status",
        type: "select",
        required: true,
        options: [
          { value: "borrowed", label: "borrowed" },
          { value: "returned", label: "returned" },
          { value: "overdue", label: "overdue" },
        ],
      },
    ],
  },
];

export const TABLE_NAMES: TableName[] = TABLES.map((t) => t.name);

/** Which column of each table is used as the human-readable label in dropdowns. */
export const LABEL_FIELDS: Record<TableName, string> = {
  authors: "name",
  books: "title",
  members: "full_name",
  loans: "id",
};
