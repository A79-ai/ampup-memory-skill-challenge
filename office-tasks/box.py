"""Not to be changed. The computer the agent works on: a Docker container or, with NO_DOCKER=1 (the Kaggle notebook), a folder
made from the same image. The folder has its own files and no internet, but it's not as locked as a container, so grading always uses Docker."""
import hashlib, io, json, os, platform, re, shutil, signal, subprocess, sys, tarfile
import httpx

HERE = os.path.dirname(os.path.abspath(__file__))
IMAGE, NO_DOCKER, BOXES = "skill-challenge:1", os.environ.get("NO_DOCKER") == "1", "/tmp/office-boxes"
CLEAN = {"PATH": "/usr/local/bin:/usr/local/sbin:/usr/sbin:/usr/bin:/sbin:/bin", "HOME": "/root", "LANG": "C.UTF-8"}

def docker(*args, **more): return subprocess.run(["docker", *args], capture_output=True, text=True, errors="replace", **more)

def ready():
    """Make the agent's computer if it isn't here yet."""
    if NO_DOCKER: return build()
    if docker("image", "inspect", IMAGE).returncode:
        print("Building the agent's Docker image once...")
        built = docker("build", "-t", IMAGE, HERE, "-f", os.path.join(HERE, "Dockerfile"))
        if built.returncode: raise SystemExit("Docker couldn't build the image. Is it running?\n" + built.stderr[-800:])

def start(box):
    if NO_DOCKER: subprocess.run(["cp", "-a", f"{BOXES}/image", f"{BOXES}/{box}"], check=True)
    else: docker("run", "-d", "--rm", "--name", box, "--network", "none", "--memory", "2g", "--pids-limit", "256", IMAGE, "sleep", "3600", check=True)

def put(box, folder, to):
    """Copy what's in a folder into the box."""
    if NO_DOCKER:
        shutil.copytree(folder, f"{BOXES}/{box}{to}", dirs_exist_ok=True)
        subprocess.run(["chown", "-R", "65534:65534", f"{BOXES}/{box}{to}"], check=True)  # the user that commands run as
    else:
        docker("exec", box, "mkdir", "-p", to, check=True)
        docker("cp", folder + "/.", f"{box}:{to}", check=True)

def sh(box, *command, timeout=None, internet=False, **env):
    """Run a command in the box."""
    if not NO_DOCKER: return docker("exec", "-i", *(x for k, v in env.items() for x in ("-e", f"{k}={v}")), box, *command, timeout=timeout)
    p = subprocess.Popen([sys.executable, "-I", os.path.join(HERE, "inside.py"), f"{BOXES}/{box}", "yes" if internet else "no", *command], env={**CLEAN, **env},
                         stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, errors="replace", start_new_session=True)
    try: out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL); p.wait()
        raise
    return subprocess.CompletedProcess(command, p.returncode, out, err)

def stop(box):
    if not NO_DOCKER: return docker("rm", "-f", box)
    for pid in filter(str.isdigit, os.listdir("/proc")):  # anything the agent left running
        try:
            if os.readlink(f"/proc/{pid}/root") == f"{BOXES}/{box}": os.kill(int(pid), signal.SIGKILL)
        except OSError: pass
    shutil.rmtree(f"{BOXES}/{box}", ignore_errors=True)

def build():
    """What `docker build` does with our Dockerfile, without Docker: unpack the image it names, then install its packages."""
    if os.path.exists(f"{BOXES}/image"): return
    recipe, making = open(os.path.join(HERE, "Dockerfile")).read(), f"{BOXES}/making"
    digest, packages = re.search(r"@(sha256:\w+)", recipe)[1], re.search(r"--no-cache-dir (.+?) \\", recipe)[1].split()
    shutil.rmtree(making, ignore_errors=True); os.makedirs(making)
    for where in ("https://mirror.gcr.io", "https://registry-1.docker.io", "https://public.ecr.aws/docker"):
        try: unpack(where + "/v2/library/python", digest, making); break
        except (httpx.HTTPError, ValueError) as e: problem = f"{where}: {e!r}"; print(problem)
    else: raise SystemExit("The agent's computer couldn't be downloaded. Is the internet on? " + problem)
    for name, kind in {"null": (1, 3), "zero": (1, 5), "urandom": (1, 9), "random": (1, 8)}.items():
        path = f"{making}/dev/{name}"
        if not os.path.exists(path): os.mknod(path, 0o20666, os.makedev(*kind)); os.chmod(path, 0o666)
    shutil.copy("/etc/resolv.conf", f"{making}/etc/resolv.conf")
    os.makedirs(f"{making}/root/task"); os.makedirs(f"{making}/logs/verifier")
    done = sh("making", "pip", "install", "-q", "--no-cache-dir", *packages, internet=True)
    if done.returncode: raise SystemExit("The agent's Python packages didn't install.\n" + done.stderr[-800:])
    subprocess.run(["chown", "-R", "65534:65534", f"{making}/root", f"{making}/logs"], check=True)
    os.rename(making, f"{BOXES}/image")

def unpack(repo, digest, folder):
    with httpx.Client(follow_redirects=True, timeout=120) as web:
        def get(kind, digest):
            url = f"{repo}/{kind}/{digest}"
            accept = {"Accept": "application/vnd.oci.image.index.v1+json, application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json"}
            r = web.get(url, headers=accept)
            if r.status_code == 401 and "Bearer" in r.headers.get("www-authenticate", ""):
                ask = dict(re.findall(r'(\w+)="([^"]*)"', r.headers["www-authenticate"]))
                token = web.get(ask.pop("realm"), params=ask).raise_for_status().json()["token"]
                web.headers["Authorization"] = "Bearer " + token
                r = web.get(url, headers=accept)
            if "sha256:" + hashlib.sha256(r.raise_for_status().content).hexdigest() != digest: raise ValueError("the download is damaged")
            return r.content
        chip = {"x86_64": "amd64", "aarch64": "arm64"}[platform.machine()]
        one = next(m["digest"] for m in json.loads(get("manifests", digest))["manifests"] if m["platform"]["architecture"] == chip)
        for layer in json.loads(get("manifests", one))["layers"]:
            with tarfile.open(fileobj=io.BytesIO(get("blobs", layer["digest"]))) as tar:
                for item in tar:
                    place, name = os.path.split(item.name)
                    if name.startswith(".wh."):  # this layer deletes a file from an earlier one
                        old = os.path.join(folder, place, name[4:])
                        shutil.rmtree(old) if os.path.isdir(old) and not os.path.islink(old) else os.path.lexists(old) and os.remove(old)
                    else: tar.extract(item, folder, filter="fully_trusted")  # its fingerprint was checked, so keep its exact permissions
