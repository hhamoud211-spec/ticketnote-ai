# GlobalProtect VPN stuck on "connecting" for a remote user
**Category:** Network/VPN

## Problem
- GlobalProtect VPN stuck on "connecting" for a remote user

## Symptoms
- user said VPN worked yesterday, now stuck on connecting at home

## Root cause
- found home router DNS was blocking the portal address

## Fix (step by step)
1. set adapter DNS to automatic, flushed DNS with ipconfig /flushdns
2. restarted the PanGPS service and reconnected

## Prevention
- if the portal does not resolve, test with nslookup before reinstalling the client

## Keywords
DNS, GlobalProtect, nslookup, PanGPS, VPN

_Generated in offline demo mode (no AI model)._
