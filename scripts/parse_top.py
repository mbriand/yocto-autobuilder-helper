#!/usr/bin/env python3

import os, sys, glob

# constants
top_header = 7
top_summary = 5
max_cols = 11

# string substitution to make thing easier to read
subs = {
    "/home/pokybuild/yocto-worker/" : "~/",
    "/build/build/tmp/work/core2-32-poky-linux/" : "/.../POKY_32/.../",
    "/build/build/tmp/work/core2-64-poky-linux/" : "/.../POKY_64/.../",
    "/recipe-sysroot-native/usr/bin/x86_64-poky-linux/../../libexec/x86_64-poky-linux/gcc/x86_64-poky-linux/" : "/...GCC.../"
}

def usage():
    print("Usage: " + sys.argv[0] + " <dest> <target>")

def list_top_outputs(logfile):
    # top delimiter
    top_start = "start: top output"
    top_end = "end: top output"

    # list of top outputs
    top_outputs = []

    # flag
    collect = False
    with open(logfile) as log:
        top_output = []
        for line in log:
            lstrip = line.strip()
            if collect:
                if lstrip.startswith(top_end):
                    collect = False
                    top_outputs.append(top_output)
                    top_output = []
                else:
                    top_output.append(lstrip)
            if lstrip.startswith(top_start):
                collect = True
                    
    return top_outputs

def summarize_top(top_outs):
    summaries = []
    kernel_summaries = []
    short_summaries = []
    for top_out in top_outs:
        summary = {}
        kernel_summary = {}
        short_summary = top_out[:top_summary]
        for line in top_out[top_header:]:
            cmd = line.split(maxsplit=max_cols)[-1]
            # kernel processes
            if cmd[0] == "[" and cmd[-1] == "]":
                kproc = cmd[1:-1].split("/")[0]
                if kproc not in kernel_summary:
                    kernel_summary[kproc] = 1
                else:
                    kernel_summary[kproc] += 1
                continue
            cmd_split = cmd.split()
            prog = cmd_split[0]
            if prog not in summary:
                summary[prog] = 1
            else:
                summary[prog] += 1
        summary = dict(sorted(summary.items(), key=lambda item: item[1], reverse=True))
        kernel_summary = dict(sorted(kernel_summary.items(), key=lambda item: item[1], reverse=True))
        
        summaries.append(summary)
        kernel_summaries.append(kernel_summary)
        short_summaries.append(short_summary)

    return (short_summaries, summaries, kernel_summaries)
    
def summarize_path(path):
    p = path
    for k, v in subs.items():
        p = p.replace(k, v)
    return p

def write_summary(short_summary, summary, kernel_summary, logfile):
    dirname = os.path.dirname(logfile)
    fname = os.path.basename(logfile)
    report_name = fname.split(".")[0] + "_summary.txt"
    outfile = os.path.join(dirname, report_name)
    out = "NOTE: program names have been shortened for better readability.\nSubstitutions are as follows:\n"
    for k, v in subs.items():
        out += (v + " = " + k + "\n")
    out += "\n"

    out += "top was invoked " + str(len(short_summary)) + " times.\n\n"

    for i in range(len(short_summary)):
        for l in short_summary[i]:
            out += (l + "\n")

        out += ("\nSummary: " + "\n")
        for k, v in summary[i].items():
            if v > 1:
                r = summarize_path(k)
                out += (str(v) + "  " + r + "\n")
        
        out += ("\nKernel Summary: " + "\n")
        for k, v in kernel_summary[i].items():
            if v > 1:
                r = summarize_path(k)
                out += (str(v) + "  " + r + "\n")
        out += ("\n")

    with open(outfile, "w") as of:
        of.write(out)

def main():
    if len(sys.argv) != 3:
        usage()
        sys.exit()
        
    dest = sys.argv[1]
    target = sys.argv[2]
    host_data_dir = "intermittent_failure_host_data"
    directory = os.path.join(dest, target)
    directory = os.path.join(directory, host_data_dir)
    for f in glob.glob(directory + "/*_top.txt"):
        outputs = list_top_outputs(f)
        short_summary, summary, kernel_summary = summarize_top(outputs)
        write_summary(short_summary, summary, kernel_summary, f)        

main()
