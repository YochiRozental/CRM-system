import createCache from "@emotion/cache";
import { prefixer } from "stylis";
import rtlPlugin from "stylis-plugin-rtl";
import { createTheme } from "@mui/material/styles";
import { heIL } from "@mui/material/locale";

// Emotion cache that runs the RTL plugin so MUI's CSS-in-JS output is
// mirrored correctly (margins, paddings, flex-direction, etc.)
export const rtlCache = createCache({
  key: "muirtl",
  stylisPlugins: [prefixer, rtlPlugin],
});

export const theme = createTheme(
  {
    direction: "rtl",
    typography: {
      fontFamily: [
        "Assistant",
        "Rubik",
        "Heebo",
        "-apple-system",
        "Segoe UI",
        "Arial",
        "sans-serif",
      ].join(","),
    },
    palette: {
      mode: "light",
      primary: { main: "#1f4e5f" },
      secondary: { main: "#c98a3e" },
      background: { default: "#f5f6f8" },
    },
    shape: { borderRadius: 10 },
  },
  heIL
);
