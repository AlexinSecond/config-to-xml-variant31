#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
sh run.sh --input examples/server.cfg --output output/server.xml
sh run.sh --input examples/course.cfg --output output/course.xml
