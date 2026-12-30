# Minecraft Shorts Studio

The actors, camera paths, village and underground collection track are staged in Minecraft Java through the upstream claude-mc-shorts filming engine. The scripts in a.txt and b.txt are original staged stories.

## Make the voice

Run Brian narration under Actions. The default for both projects is en-US-BrianNeural at +24% with word timing. A blank script voices both stories. A script entered through the form generates short.mp3 and short.json. Use cleared public text. The runner discards video artifacts after five days, so download the final cut when the job finishes.

## Camera stages

Use Film on Java on a standard hosted runner. Kevin takes market, tunnel and refund. The bridge takes bridge, boat, village, marina and finish. The renderer exports 720 by 1280 at 60 frames per second in portrait. Keep the actors sufficiently far from the camera at both ends of a move. The editor preserves the entire frame. Check the shot grid for visible faces, the feet during walking shots and readable trades. The cart in the tunnel is a hopper minecart entity riding powered rail.

## Assemble

In Cut and review, use story a for Kevin or b for the bridge. Paste the relevant completed film run numbers separated by spaces, then enter the matching Brian workflow run number. The action pulls the recorded shots and narration, generates the subtitles and game sounds, encodes the video and checks voice alignment, frame count, black frames, static stretches and technical format. Get the release artifact from that run. The timing in edit.py follows the words in the paired scripts.

The studio fetches the pinned Java filming engine from its upstream GitHub repository at run time. Minecraft assets resolve on the filming and editing runners. GitHub project source is public. Footage stays in temporary Actions artifacts.
