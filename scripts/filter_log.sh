#!/bin/bash

input=$1
from=$2
to=$3
output=$4

head -n 1 "$input" > "$output"

awk -F',' -v f="$from" -v t="$to" '
NR>1 && $1>=f && $1<=t {print}
' "$input" >> "$output"
