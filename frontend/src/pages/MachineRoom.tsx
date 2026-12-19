
import {
  Cpu,
  Play,
  Pause,
  RotateCcw,
  SkipForward,
  MemoryStick,
  Terminal,
  Activity,
} from "lucide-react";
import "./MachineRoom.css";

const registers = ["R0", "R1", "R2", "R3", "R4", "R5", "R6", "R7"];

function MachineRoom() {
  return (
    <div className="machine-room">
      <div className="page-heading">
        <div>
          <div className="eyebrow">WORKSPACE / CPU ENGINE</div>
          <h1>Machine Room</h1>
          <p>Inspect, execute and understand your virtual processor.</p>
        </div>

        <div className="engine-status">
          <span className="status-dot" />
          ENGINE IDLE
        </div>
      </div>

      <div className="machine-toolbar">
        <div className="toolbar-left">
          <span className="program-indicator" />
          <span>UNTITLED_PROGRAM.asm</span>
        </div>

        <div className="execution-controls">
          <button title="Reset"><RotateCcw size={16} /></button>
          <button title="Step"><SkipForward size={16} /></button>
          <button title="Pause"><Pause size={16} /></button>
          <button className="run-button" title="Run">
            <Play size={15} fill="currentColor" />
            RUN
          </button>
        </div>
      </div>

      <div className="machine-grid">
        <section className="machine-panel editor-panel">
          <div className="panel-heading">
            <div><Terminal size={16} /> ASSEMBLY EDITOR</div>
            <span>ASM</span>
          </div>

          <div className="editor-placeholder">
            <div className="line-number">01</div>
            <code>LOAD R1, 10</code>
            <div className="line-number">02</div>
            <code>LOAD R2, 20</code>
            <div className="line-number">03</div>
            <code>ADD R1, R2</code>
            <div className="line-number">04</div>
            <code>STORE R1, 100</code>
            <div className="line-number">05</div>
            <code>HALT</code>
          </div>

          <div className="editor-footer">
            <span>5 INSTRUCTIONS</span>
            <span>READ ONLY PREVIEW</span>
          </div>
        </section>

        <section className="machine-panel registers-panel">
          <div className="panel-heading">
            <div><Cpu size={16} /> CPU REGISTERS</div>
            <span>8 GPR</span>
          </div>

          <div className="register-list">
            {registers.map((register) => (
              <div className="register-row" key={register}>
                <span>{register}</span>
                <code>0x00000000</code>
              </div>
            ))}
          </div>

          <div className="register-footer">
            <span>ZERO FLAG</span>
            <span>CARRY FLAG</span>
            <span>NEGATIVE FLAG</span>
            <span>OVERFLOW FLAG</span>
          </div>
        </section>

        <section className="machine-panel memory-panel">
          <div className="panel-heading">
            <div><MemoryStick size={16} /> MEMORY</div>
            <span>256 BYTES</span>
          </div>

          <div className="memory-summary">
            <div>
              <span>PROGRAM COUNTER</span>
              <strong>0x00</strong>
            </div>
            <div>
              <span>MEMORY USAGE</span>
              <strong>0 / 256 B</strong>
            </div>
          </div>

          <div className="memory-empty">
            Memory inspection will appear here.
          </div>
        </section>

        <section className="machine-panel trace-panel">
          <div className="panel-heading">
            <div><Activity size={16} /> EXECUTION TRACE</div>
            <span>LIVE</span>
          </div>

          <div className="trace-empty">
            <Activity size={25} />
            <p>Waiting for execution events</p>
            <span>Run or step through a program to inspect its execution.</span>
          </div>
        </section>
      </div>
    </div>
  );
}

export default MachineRoom;
