#!/bin/bash

input=$1
output=$2

echo "timestamp,level,event_id" > "$output"

awk '
{
    # Extract timestamp
    match($0, /\[([^]]+)\]/, t)
    timestamp = t[1]

    # Extract HTTP status code
    match($0, /"[^"]*" ([0-9]{3})/, s)
    status = s[1]

    # Determine level
    level = "notice"
    if (status >= 400) level = "error"

    # Map event codes
    event = ""
    if (status == 200) event="E1"
    else if (status == 404) event="E2"
    else if (status == 500) event="E3"
    else if (status == 403) event="E4"
    else if (status == 301) event="E5"
    else if (status == 302) event="E6"

    print timestamp "," level "," event
}' "$input" >> "$output"
