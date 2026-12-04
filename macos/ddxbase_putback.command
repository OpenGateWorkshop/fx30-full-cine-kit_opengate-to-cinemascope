#!/bin/bash
# FX30 (firmware 6.01): Put back ddxbase_fx30_v1 (DDX4 atomic commit word restored first, then DDX5 cave zeroed).
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply ddxbase-putback "$@"
