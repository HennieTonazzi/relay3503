import json, base64, urllib.request, urllib.error, ssl

def send(spec, ctx):
    url = spec["url"]
    method = spec.get("method", "GET").upper()
    headers = dict(spec.get("headers", {}))
    body = spec.get("body")
    if isinstance(body, (dict, list)):
        body = json.dumps(body).encode()
        if not any(k.lower() == "content-type" for k in headers):
            headers["content-type"] = "application/json"
    elif isinstance(body, str):
        body = body.encode()
    out = {"label": spec.get("label", url), "method": method, "url": url}
    r = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        resp = urllib.request.urlopen(r, timeout=45, context=ctx)
        status, hdrs, data = resp.status, dict(resp.headers), resp.read()
    except urllib.error.HTTPError as e:
        status, hdrs, data = e.code, dict(e.headers), e.read()
    except Exception as e:
        status, hdrs, data = -1, {}, ("ERR " + repr(e)).encode()
    out["status"] = status
    out["headers"] = hdrs
    out["body"] = data.decode("utf-8", "replace")[:40000]
    out["body_len"] = len(data)
    return out

def main():
    cfg = json.load(open("request.json"))
    specs = cfg.get("requests") or [cfg]
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    res = []
    for s in specs:
        try:
            res.append(send(s, ctx))
        except Exception as e:
            res.append({"label": s.get("label", "?"), "status": -2, "body": repr(e)})
    json.dump({"results": res}, open("response.json", "w"), indent=1, ensure_ascii=False)
    print("done", [r.get("status") for r in res])

main()
