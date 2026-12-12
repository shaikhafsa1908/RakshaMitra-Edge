import { HashRouter, Navigate, Route, Routes } from "react-router-dom";
import { Shell } from "./components/layout/Shell";
import { AppProvider } from "./lib/store";
import Assistant from "./pages/Assistant";
import History from "./pages/History";
import Learn from "./pages/Learn";
import LinkScanner from "./pages/Link";
import Message from "./pages/Message";
import Overview from "./pages/Overview";
import Privacy from "./pages/Privacy";
import Screenshot from "./pages/Screenshot";
import Settings from "./pages/Settings";
import Threats from "./pages/Threats";
import Voice from "./pages/Voice";

export function AppRoutes() {
  return (
    <Routes>
      <Route element={<Shell />}>
        <Route index element={<Overview />} />
        <Route path="message" element={<Message />} />
        <Route path="link" element={<LinkScanner />} />
        <Route path="screenshot" element={<Screenshot />} />
        <Route path="voice" element={<Voice />} />
        <Route path="assistant" element={<Assistant />} />
        <Route path="threats" element={<Threats />} />
        <Route path="history" element={<History />} />
        <Route path="learn" element={<Learn />} />
        <Route path="privacy" element={<Privacy />} />
        <Route path="settings" element={<Settings />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}

export default function App() {
  return <AppProvider><HashRouter><AppRoutes /></HashRouter></AppProvider>;
}
