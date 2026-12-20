# ForgeAI roadmap

Order follows the owner's preferred sequence; the Machine Room is the centrepiece.

- [x] Application shell, design system, Overview
- [x] Backend connection layer for every route in openapi.json
- [x] Machine Room: CPU controls, registers, flags, memory, datapath, observed trace
- [ ] Machine Room: assembly editor that loads and runs a program — waits on the backend source (no program-loading route in openapi.json; the /ws/cpu protocol is unknown)
- [ ] Map exact CPU state field names — waits on a sample GET /cpu/state reply or the backend source
- [x] Vision Lab: start, stop, status, pipeline view
- [ ] Vision Lab: camera, landmarks, live gestures, real gesture-to-command table — waits on the backend source
- [x] Projects and Experiments workspaces
- [ ] Event Monitor — waits on the Event Broker socket path and message format
- [ ] Experiment result charts — waits on a sample results reply
- [ ] Polish and end-to-end validation against the running backend
