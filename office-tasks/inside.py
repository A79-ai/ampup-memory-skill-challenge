"""Not to be changed. Runs one command inside a box folder (see box.py): inside.py FOLDER INTERNET COMMAND..."""
import ctypes, os, platform, struct, sys

folder, internet, command = sys.argv[1], sys.argv[2], sys.argv[3:]
os.chroot(folder); os.chdir("/root/task" if os.path.isdir("/root/task") else "/")
if internet != "yes":
    # An ordinary user can't leave the folder, or look into the scorer, which has the key.
    os.setgroups([]); os.setresgid(65534, 65534, 65534); os.setresuid(65534, 65534, 65534)
    # A kernel filter that refuses internet sockets, for this command and everything it starts.
    chip, socket = {"x86_64": (0xC000003E, 41), "aarch64": (0xC00000B7, 198)}[platform.machine()]
    load, equal, least, reply = 0x20, 0x15, 0x35, 0x06
    steps = [(load, 0, 0, 4), (equal, 0, 8, chip),       # calls made another chip's way are refused
             (load, 0, 0, 0), (least, 6, 0, 0x40000000),  # so are x32 calls
             (equal, 5, 0, 425),                          # and io_uring, which can open sockets
             (equal, 0, 3, socket), (load, 0, 0, 16), (equal, 2, 0, 2), (equal, 1, 0, 10),  # IPv4 and IPv6
             (reply, 0, 0, 0x7FFF0000), (reply, 0, 0, 0x50000 | 101)]
    code = ctypes.create_string_buffer(b"".join(struct.pack("HBBI", *s) for s in steps))
    libc = ctypes.CDLL(None, use_errno=True)
    if libc.prctl(38, 1, 0, 0, 0) or libc.prctl(22, 2, ctypes.create_string_buffer(struct.pack("HxxxxxxP", len(steps), ctypes.addressof(code)))): sys.exit("The internet couldn't be blocked.")
os.execvp(command[0], command)
