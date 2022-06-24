#!/usr/bin/env python3
#
# SPDX-License-Identifier: GPL-2.0-only
#

import os, subprocess, sys

def usagedir():
     print("Usage: " + sys.argv[0] + " <src> <dest> <target>")
    
def main():
    if len(sys.argv) != 4:
        usage()
        sys.exit()
            
    builddir = sys.argv[1]
    dest = sys.argv[2]
    target = sys.argv[3]
    directory = os.path.join(dest, target)
    subprocess.run(["mkdir", "-p", directory])

    bsdir = os.path.join(builddir, "tmp/buildstats")
    os.chdir(bsdir)
    for timestamp in os.listdir(bsdir):
        print(timestamp)
        subprocess.check_call("tar -I zstd -cf "+ timestamp+".tar.zst " + timestamp+"/*", shell=True)
        subprocess.run(["mv", timestamp+".tar.zst", directory])    

main()
