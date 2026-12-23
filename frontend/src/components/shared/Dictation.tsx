import { useEffect, useRef, useState } from "react";
import Button from "./Button";
import StatusMessage from "./StatusMessage";

const LANGUAGE = "en-US";
const NOTICE_KEY = "laidoff-dictation-notice";
const ONLINE_KEY = "laidoff-dictation-online";

type SpeechResult = {
  isFinal: boolean;
  0: { transcript: string };
};

type SpeechResultEvent = {
  resultIndex: number;
  results: ArrayLike<SpeechResult>;
};

type SpeechErrorEvent = {
  error: string;
};

type Recognition = {
  continuous: boolean;
  interimResults: boolean;
  lang: string;
  processLocally?: boolean;
  onresult: ((event: SpeechResultEvent) => void) | null;
  onerror: ((event: SpeechErrorEvent) => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
  abort: () => void;
};

type RecognitionConstructor = {
  new (): Recognition;
  available?: (options: {
    langs: string[];
    processLocally?: boolean;
    quality?: string;
  }) => Promise<string>;
  install?: (options: { langs: string[]; processLocally?: boolean }) => Promise<boolean>;
};

type Props = {
  id: string;
  value: string;
  onChange: (value: string) => void;
  readOnly?: boolean;
  active?: boolean;
  rows?: number;
};

function recognitionConstructor(): RecognitionConstructor | null {
  const speechWindow = window as Window & {
    SpeechRecognition?: RecognitionConstructor;
    webkitSpeechRecognition?: RecognitionConstructor;
  };
  return speechWindow.SpeechRecognition ?? speechWindow.webkitSpeechRecognition ?? null;
}

function remembered(key: string) {
  try {
    return window.localStorage.getItem(key) === "yes";
  } catch {
    return false;
  }
}

function remember(key: string) {
  try {
    window.localStorage.setItem(key, "yes");
  } catch {
    // The notice can be shown again if storage is unavailable.
  }
}

function joinSpoken(before: string, spoken: string, after: string) {
  const lead = before && spoken && !/\s$/.test(before) && !/^\s/.test(spoken) ? " " : "";
  const tail = after && spoken && !/^\s/.test(after) && !/\s$/.test(spoken) ? " " : "";
  return `${before}${lead}${spoken}${tail}${after}`;
}

async function onDeviceReady(Constructor: RecognitionConstructor) {
  if (typeof Constructor.available !== "function") {
    return false;
  }
  try {
    let status = await Constructor.available({
      langs: [LANGUAGE],
      processLocally: true,
      quality: "dictation",
    });
    if (status === "downloadable" && typeof Constructor.install === "function") {
      const installed = await Constructor.install({ langs: [LANGUAGE], processLocally: true });
      if (installed) {
        status = await Constructor.available({
          langs: [LANGUAGE],
          processLocally: true,
          quality: "dictation",
        });
      }
    }
    return status === "available";
  } catch {
    return false;
  }
}

export default function Dictation({ id, value, onChange, readOnly = false, active = true, rows = 6 }: Props) {
  const supported = recognitionConstructor() !== null;
  const [listening, setListening] = useState(false);
  const [notice, setNotice] = useState<"first" | "online" | null>(null);
  const [message, setMessage] = useState("");

  const textareaRef = useRef<HTMLTextAreaElement | null>(null);
  const recognitionRef = useRef<Recognition | null>(null);
  const wantListening = useRef(false);
  const prefixRef = useRef("");
  const suffixRef = useRef("");
  const committedRef = useRef("");
  const valueRef = useRef(value);
  const onChangeRef = useRef(onChange);
  valueRef.current = value;
  onChangeRef.current = onChange;

  function publish(spoken: string) {
    const next = joinSpoken(prefixRef.current, spoken, suffixRef.current);
    valueRef.current = next;
    onChangeRef.current(next);
    const cursor = joinSpoken(prefixRef.current, spoken, "").length;
    window.requestAnimationFrame(() => {
      const field = textareaRef.current;
      if (!field) {
        return;
      }
      field.focus();
      field.setSelectionRange(cursor, cursor);
    });
  }

  function stopListening() {
    wantListening.current = false;
    const recognition = recognitionRef.current;
    recognitionRef.current = null;
    if (recognition) {
      recognition.onresult = null;
      recognition.onerror = null;
      recognition.onend = null;
      try {
        recognition.stop();
      } catch {
        recognition.abort();
      }
    }
    setListening(false);
  }

  function startRecognition(onDevice: boolean) {
    const Constructor = recognitionConstructor();
    if (!Constructor) {
      return;
    }
    const field = textareaRef.current;
    const start = field?.selectionStart ?? valueRef.current.length;
    prefixRef.current = valueRef.current.slice(0, start);
    suffixRef.current = valueRef.current.slice(start);
    committedRef.current = "";
    const recognition = new Constructor();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = LANGUAGE;
    if (onDevice) {
      recognition.processLocally = true;
    }
    recognition.onresult = (event) => {
      let interim = "";
      for (let index = event.resultIndex; index < event.results.length; index += 1) {
        const result = event.results[index];
        const transcript = result[0]?.transcript ?? "";
        if (result.isFinal) {
          committedRef.current = `${committedRef.current}${committedRef.current && transcript ? " " : ""}${transcript}`.trim();
        } else {
          interim += transcript;
        }
      }
      const spoken = `${committedRef.current}${committedRef.current && interim ? " " : ""}${interim}`.trim();
      if (spoken) {
        setMessage("");
        publish(spoken);
      }
    };
    recognition.onerror = (event) => {
      if (event.error === "not-allowed" || event.error === "service-not-allowed") {
        setMessage("Microphone access was denied.");
        stopListening();
        return;
      }
      if (event.error === "network") {
        setMessage("The speech connection failed.");
        stopListening();
        return;
      }
      if (event.error === "no-speech") {
        setMessage("No speech was heard.");
        return;
      }
      if (event.error === "audio-capture") {
        setMessage("The microphone is unavailable.");
        stopListening();
      }
    };
    recognition.onend = () => {
      if (!wantListening.current || recognitionRef.current !== recognition) {
        return;
      }
      try {
        recognition.start();
      } catch {
        setMessage("The speech connection failed.");
        stopListening();
      }
    };
    recognitionRef.current = recognition;
    wantListening.current = true;
    setMessage("");
    setListening(true);
    try {
      recognition.start();
    } catch {
      setMessage("The speech connection failed.");
      stopListening();
    }
  }

  async function beginListening() {
    const Constructor = recognitionConstructor();
    if (!Constructor || readOnly) {
      return;
    }
    if (await onDeviceReady(Constructor)) {
      startRecognition(true);
      return;
    }
    if (remembered(ONLINE_KEY)) {
      startRecognition(false);
      return;
    }
    setNotice("online");
  }

  function onMicClick() {
    if (listening || wantListening.current) {
      stopListening();
      return;
    }
    setMessage("");
    if (!remembered(NOTICE_KEY)) {
      setNotice("first");
      return;
    }
    void beginListening();
  }

  useEffect(() => {
    if (!active) {
      stopListening();
      setNotice(null);
    }
  }, [active]);

  useEffect(() => {
    const onLeave = () => stopListening();
    window.addEventListener("pagehide", onLeave);
    return () => {
      window.removeEventListener("pagehide", onLeave);
      stopListening();
    };
  }, []);

  return (
    <div className="dictation">
      {message ? <StatusMessage kind="error" className="error" message={message} /> : null}
      {notice ? (
        <div className="dictation-notice" role="dialog" aria-labelledby={`${id}-dictation-notice`}>
          <p id={`${id}-dictation-notice`}>
            {notice === "first"
              ? "Dictation uses the browser's speech recognition. The browser may send audio to an outside service."
              : "On-device recognition is not available. Use the online service? The browser may send audio to an outside service."}
          </p>
          <div className="dictation-notice-actions">
            <Button
              type="button"
              onClick={() => {
                const pending = notice;
                setNotice(null);
                if (pending === "first") {
                  remember(NOTICE_KEY);
                  void beginListening();
                  return;
                }
                remember(ONLINE_KEY);
                startRecognition(false);
              }}
            >
              Continue
            </Button>
            <Button type="button" variant="secondary" onClick={() => setNotice(null)}>
              Not now
            </Button>
          </div>
        </div>
      ) : null}
      <div className="dictation-box">
        <textarea
          id={id}
          ref={textareaRef}
          rows={rows}
          value={value}
          readOnly={readOnly}
          onChange={(event) => onChange(event.target.value)}
        />
        {supported ? (
          <button
            type="button"
            className={listening ? "dictation-mic is-listening" : "dictation-mic"}
            aria-label={listening ? "Stop dictation" : "Start dictation"}
            aria-pressed={listening}
            disabled={readOnly}
            onClick={onMicClick}
          >
            {listening ? "Listening" : "Dictate"}
          </button>
        ) : null}
      </div>
    </div>
  );
}
