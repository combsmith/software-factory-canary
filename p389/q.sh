#!/bin/sh
# A line inserted after line 1 by the third push, above thread D's line.
# Window 3 (issue 389): a file for review threads, which the queue App resolves.
for f in $(ls *.log); do
    grep ERROR $f >> /tmp/errors  # line 4, changed by the second push
done  # line 5, changed by trial P-88's first push
