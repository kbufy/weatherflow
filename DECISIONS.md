# Decisions

## Raw data is never edited
The API's answers are saved untouched in data/raw/, and every later step
reads from there. This means I can fix and rerun the transform step without
downloading again, and when a number looks wrong I can check what the
source actually said.

## Why SQLite and not a big database server
With SQLite instead of database server like MySQL there is no need to maintain or manage such entity.
Since SQLite lives on the same disk as the project, no unnecessary fees are applied.
Also, it excels in read performance and other possibilities, e.g. local testing.

## Why upsert instead of deleting and re-inserting
Upserting is faster since there's fewer operations to do; no need to delete and re-insert values.
Keeping it this way also guarantee data integrity and prevents unnecessary entities to be created 
as well as possibility of data loss.

## Why missing values stay empty instead of 0
Leaving zeros in database could be misinterpreted during data read.
E.g. instead of missing temperature value, the project would treat zeros as a 0 C°.