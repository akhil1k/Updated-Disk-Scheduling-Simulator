def fcfs(head, original_requests):
    requests = original_requests.copy()
    sequence = []
    seek_time = 0
    for it in requests:
        sequence.append(it)
        seek_time += abs(it - head)
        head = it
    return sequence, seek_time


def sstf(head, request):
    sequence = []
    seekTime = 0
    req = request[:]
    while req:
        closest = min(req, key=lambda x: abs(head - x))
        seekTime += abs(head - closest)
        head = closest
        req.remove(closest)
        sequence.append(head)
    return sequence, seekTime


def scan(head, original_requests, disk_size=200, direction='right'):
    requests = original_requests.copy()
    disk_size = disk_size-1
    sequence = []
    seektime = 0
    if not requests:
        return sequence, seektime
    requests.sort()
    left = [r for r in requests if r < head][::-1]
    right = [r for r in requests if r >= head]
    
    if direction == 'left':
        for r in left:
            seektime += abs(head - r)
            head = r
            sequence.append(r)
        if left:
            seektime += abs(head - 0)
            head = 0
            sequence.append(head)
        for r in right:
            seektime += abs(head - r)
            head = r
            sequence.append(r)
    else: 
        for r in right:
            seektime += abs(head - r)
            head = r
            sequence.append(r)
        if right:
            seektime += abs(head - disk_size)
            head = disk_size
            sequence.append(head)
        for r in left:
            seektime += abs(head - r)
            head = r
            sequence.append(r)
    return sequence, seektime


def c_scan(head, original_requests, disk_size=200, direction='right'):
    requests = original_requests.copy()
    disk_size = disk_size-1
    sequence = []
    seektime = 0
    if not requests:
        return sequence, seektime
    requests.sort()
    left = [r for r in requests if r < head]
    right = [r for r in requests if r >= head]

    if direction == 'left':
        for r in reversed(left):
            seektime += abs(head - r)
            head = r
            sequence.append(r)
        if left:
            seektime += abs(head - 0)
            head = 0
            sequence.append(head)
            seektime += abs(head - disk_size)
            head = disk_size
            sequence.append(head)
        for r in reversed(right):
            seektime += abs(head - r)
            head = r
            sequence.append(r)
    else: 
        for r in right:
            seektime += abs(head - r)
            head = r
            sequence.append(r)
        if right:
            seektime += abs(head - disk_size)
            head = disk_size
            sequence.append(head)
            seektime += abs(head - 0)
            head = 0
            sequence.append(head)
        for r in left:
            seektime += abs(head - r)
            head = r
            sequence.append(r)
    return sequence, seektime


def look(head, original_requests, direction='right'):
    requests = original_requests.copy()
    sequence = []
    seektime = 0
    if not requests:
        return sequence, seektime
    requests.sort()
    left = [r for r in requests if r < head][::-1]
    right = [r for r in requests if r >= head]

    if direction == 'left':
        for r in left:
            seektime += abs(head - r)
            head = r
            sequence.append(r)
        for r in right:
            seektime += abs(head - r)
            head = r
            sequence.append(r)
    else:  
        for r in right:
            seektime += abs(head - r)
            head = r
            sequence.append(r)
        for r in left:
            seektime += abs(head - r)
            head = r
            sequence.append(r)
    return sequence, seektime


def c_look(head, original_requests, direction='right'):
    requests = original_requests.copy()
    sequence = []
    seektime = 0
    if not requests:
        return sequence, seektime
    requests.sort()
    left = [r for r in requests if r < head]
    right = [r for r in requests if r >= head]

    if direction == 'left':
        for r in reversed(left):
            seektime += abs(head - r)
            head = r
            sequence.append(r)
        if right:
            seektime += abs(head - right[-1])
            head = right[-1]
            sequence.append(head)
        for r in reversed(right[:-1]):
            seektime += abs(head - r)
            head = r
            sequence.append(r)
    else:  
        for r in right:
            seektime += abs(head - r)
            head = r
            sequence.append(r)
        if left:
            seektime += abs(head - left[0])
            head = left[0]
            sequence.append(head)
        for r in left[1:]:
            seektime += abs(head - r)
            head = r
            sequence.append(r)
    return sequence, seektime
