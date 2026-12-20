# OJT Database Copy

`technosh_data_ojt.sql` creates the local database schema and adds synthetic sample records. It does not contain records copied from the live local database, real account hashes, employee contact details, sessions, or visitor logs.

## Import

1. In phpMyAdmin, create a new database named `technosh_data_ojt` using `utf8mb4`.
2. Select that empty database and import `technosh_data_ojt.sql`.
3. In the OJT project copy, create `technoshine-db.php` in the project root:

   ```php
   <?php
   return [
       'host' => '127.0.0.1',
       'name' => 'technosh_data_ojt',
       'user' => 'root',
       'pass' => '',
   ];
   ```

   Keep this file local and do not commit it.

## Demo login

- Email: `ojt-admin@example.test`
- Password: `OjtDemoOnly2026!`

These credentials are for local OJT practice only. Do not use them on a public or production server.
