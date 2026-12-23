#!/bin/bash

. $(dirname $0)/../../include.rc

# Each run owns its brick processes, mount and temporary directories. Keep the
# operations separate so refreshing one parent cannot conceal the other bug.
TEST env DHT_OPERATION=rmdir python3 $(dirname $0)/parent-layout-recovery.py
TEST env DHT_OPERATION=rename python3 $(dirname $0)/parent-layout-recovery.py
