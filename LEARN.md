# Learn this project in 7 days

About 25 minutes a day. **The rule:** close the file, then write or say what you remember. If you can't, read it again. That is normal.

Miss a day? Just continue with the next one.

## Day 1: Use it
Load the demo data and try every command in the README. Then try to break it: ship too much, or move a pallet that doesn't exist.
**Explain:** What does this program do, in two sentences?

## Day 2: The tables
Read `schema.sql`. On paper, draw the four tables and connect them.
**Explain:** Why does `pallets` store `product_id` and not the product name?

## Day 3: Receive a pallet
Read `receive_pallet` in `tracker.py`, line by line.
**Explain:** What are the three checks before anything is saved? What does `with db:` do?

## Day 4: SQL questions
Read `stock_levels`. Then delete the query and write it again from memory.
**Explain:** Why `LEFT JOIN` and not `JOIN`? (Hint: a product with no pallets.)

## Day 5: Tests
Read three tests. In `ship`, change `>` to `>=`, run `pytest` and see what happens. Then change it back.
**Explain:** Which test failed, and why did it notice the mistake? Why do we test things that should fail?

Extra: write your own test. Ship everything on a pallet and check that the stock is 0.

## Day 6: Make it yours
Add one thing yourself, without copying the answer:
- **Easy:** a command `empty` that lists pallets with quantity 0
- **Medium:** a command `where TAPE` that shows every location of a product
- **Harder:** block a location that already has a pallet

Write a test for it, then save your work with a clear commit message.

## Day 7: Say it out loud
Record yourself answering these. Two minutes each.
1. What does the project do, and why did you make it?
2. How does shipping an item work, from the command to the database?
3. What would you improve next?
4. How did you use AI? *(A good, honest answer: "AI helped me build the first version. I studied every part, and I added this feature myself.")*

When you can answer all four, put it on your CV.
