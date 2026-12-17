# Image delivery audit

The source scan found 49 distinct stock photo IDs. Cloudinary retrieved 19. Those photos were uploaded to permanent storage and verified by GET. The remaining 30 returned 404 through Cloudinary fetch. The seed catalog uses project assets or travel fallbacks for those slots.

## Failed photo IDs

- photo-1495277069062-9c6dcf488336
- photo-1495559818685-755b0e1c5c9c
- photo-1501616222865-fbf4faa6a5f5
- photo-1503256201825-6c5d30c5c8c3
- photo-1504849877765-af2502b6a248
- photo-1505238689655-ff0c4afdbfe3
- photo-1506898665005-75f4dee8c4d6
- photo-15084411980dff4a2f0c8c4e3
- photo-1509343256512-d2a7d7fec134
- photo-1512272907776-52b9d06fcabe
- photo-1512486134572-4dc5b3804d43
- photo-1515606405410-2e23f6c5e180
- photo-1518269835889-49d942b3c0be
- photo-1519817650390-64a93db511d6
- photo-1520852181905-4efc5bd2e0d1
- photo-1522695281389-a1c0a8b2d1f5
- photo-1523413118799-844c6a411058
- photo-1524135320666-9f4997f72db0
- photo-1528656816064-711f22b0d1ed
- photo-1528686942088-66fc2c5ec9cd
- photo-1529458531109-4a93c3b3e2dc
- photo-1543062995-83731b8b5ca5
- photo-1548372937-0f72e67f1e1b
- photo-1552921335-0d3009eba99b
- photo-1554277203-9ff8495e2260
- photo-1561640575-5ec3c4cddb7e
- photo-1585896577452-181c5ac87034
- photo-1589916916655-7935f8edb7c7
- photo-1589920137226-781d94ab1d13
- photo-1589954446973-5af1ae6578bb

## Unavailable hero layers

These URLs returned HTTP 404. Replacement photos preserve the layer structure but differ from the original artwork.

- https://raft-blast-61784561.figma.site/_assets/v11/16b5007d9c93971e26ffe4e0e3e37946f6bd538c.png
- https://raft-blast-61784561.figma.site/_assets/v11/8a7f8af50e0ce92ec2e228e7b0b4112178c51cf1.png
- https://raft-blast-61784561.figma.site/_assets/v11/864afe00e41e2fa20a5aa546e15cb807e0f81384.png
- https://raft-blast-61784561.figma.site/_assets/v11/7536d7b60a1fce482cf6edf3f0bffd3bad5d0f8a.png
- https://raft-blast-61784561.figma.site/_assets/v11/392db6a6a6b98e868bd7f8d3f55bb719d51e5028.png
- https://raft-blast-61784561.figma.site/_assets/v11/c6a6d8ef49bca43f708aa852692942c45ec950d4.png
- https://raft-blast-61784561.figma.site/_assets/v11/ba75252bab2b1c510987b74837770f7bc8a6b2d4.png

## Deployment

The Railway Docker command runs python -m scripts.sync_images --apply before Uvicorn with a 120 second limit. A custom start command must include this step separately. For a read-only preview use python -m scripts.sync_images with the target DATABASE_URL configured. The command never initializes tables. It skips missing tables and rechecks each value before writing. Rerun after a timeout or if tables were created after startup.

Set CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY and CLOUDINARY_API_SECRET in Railway. The image catalog uses the wmra6iks account. Existing files in uploads are migrated if mounted. Lost originals for people or library entries need manual recovery. Arbitrary third-party hosts are left untouched to avoid requesting untrusted URLs from the backend.

The signed endpoint test used a temporary SQLite media table. Production database contents and the deployed frontend require separate verification.
