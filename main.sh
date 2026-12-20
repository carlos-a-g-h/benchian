#!/bin/bash

HELP="
USAGE:

# $0 [PROJECTDIR]
"

MDIR=$(dirname "$0")

TMP="$1"
if [ -z "$TMP" ]
then
	echo "$HELP"
	exit 1
fi
PROJECTDIR=$(realpath -e "$TMP")

python3 "$MDIR/main_debootstrap.py" "$PROJECTDIR"
if [ $? -eq 0 ]
then
	bash "$PROJECTDIR/scripts/debootstrap.sh"
else
	echo "FAILED!?"
	exit 1
fi
