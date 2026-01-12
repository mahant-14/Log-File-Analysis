#!/bin/bash

logfile=$1

# Check Apache timestamp format
if awk '{print $4}' "$logfile" | grep -q '\['; then
    exit 0
else
    echo "Invalid Apache log format"
    exit 1
fi
