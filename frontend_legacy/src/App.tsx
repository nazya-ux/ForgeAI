
import { BrowserRouter, Routes, Route } from "react-router-dom";
import MainLayout from "./layouts/MainLayout";
import MachineRoom from "./pages/MachineRoom";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<MainLayout />}>
          <Route path="/" element={<MachineRoom />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
