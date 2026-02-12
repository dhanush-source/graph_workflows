"use client";

import { CopilotChat } from "@copilotkit/react-ui";
import {
  useCoAgent,
  useCoAgentStateRender,
  useLangGraphInterrupt,
} from "@copilotkit/react-core";
import { useState } from "react";

interface RecommendationInput {
  members: Record<string, number> | null;
  sum_insured: number | null;
  pincode: string | null;
  follow_up_question: string | null;
}

interface ListItems {
  title: string;
  items: string[];
}

interface TableItem {
  title: string;
  headers: string[];
  rows: string[][];
}

interface Recommendation {
  quick_analysis: ListItems;
  features_table: TableItem;
  considerations: ListItems[];
  Conclusion: string;
}

interface AgentState {
  messages: unknown[];
  recommendation_input: RecommendationInput | null;
  recommendation: Recommendation | null;
}

function InterruptHandler() {
  const [input, setInput] = useState("");

  useLangGraphInterrupt({
    render: ({ event, resolve }) => {
      const question =
        typeof event.value === "string"
          ? event.value
          : JSON.stringify(event.value);

      return (
        <div className="p-4 my-2 bg-blue-50 border border-blue-200 rounded-lg">
          <p className="text-sm font-medium text-blue-800 mb-3">{question}</p>
          <div className="flex gap-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && input.trim()) {
                  resolve(input.trim());
                  setInput("");
                }
              }}
              placeholder="Type your answer..."
              className="flex-1 px-3 py-2 border border-blue-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
            <button
              onClick={() => {
                if (input.trim()) {
                  resolve(input.trim());
                  setInput("");
                }
              }}
              className="px-4 py-2 bg-blue-600 text-white text-sm rounded-md hover:bg-blue-700"
            >
              Send
            </button>
          </div>
        </div>
      );
    },
  });

  return null;
}

function RecommendationDisplay({ rec }: { rec: Recommendation }) {
  return (
    <div className="space-y-6 p-4">
      <div>
        <h3 className="text-lg font-bold">{rec.quick_analysis.title}</h3>
        <ul className="list-disc pl-5 mt-2 space-y-1">
          {rec.quick_analysis.items.map((item, i) => (
            <li key={i} className="text-sm">{item}</li>
          ))}
        </ul>
      </div>

      <div>
        <h3 className="text-lg font-bold">{rec.features_table.title}</h3>
        <div className="overflow-x-auto mt-2">
          <table className="min-w-full border text-sm">
            <thead>
              <tr className="bg-gray-100">
                {rec.features_table.headers.map((h, i) => (
                  <th key={i} className="border px-3 py-2 text-left">{h}</th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rec.features_table.rows.map((row, i) => (
                <tr key={i}>
                  {row.map((cell, j) => (
                    <td key={j} className="border px-3 py-2">{cell}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {rec.considerations.map((c, i) => (
        <div key={i}>
          <h4 className="font-semibold">{c.title}</h4>
          <ul className="list-disc pl-5 mt-1 space-y-1">
            {c.items.map((item, j) => (
              <li key={j} className="text-sm">{item}</li>
            ))}
          </ul>
        </div>
      ))}

      <div className="p-3 bg-green-50 border border-green-200 rounded-lg">
        <h4 className="font-bold text-green-800">Conclusion</h4>
        <p className="text-sm mt-1">{rec.Conclusion}</p>
      </div>
    </div>
  );
}

export default function HomePage() {
  const { state } = useCoAgent<AgentState>({
    name: "default",
    initialState: {
      messages: [],
      recommendation_input: null,
      recommendation: null,
    },
  });

  useCoAgentStateRender<AgentState>({
    name: "default",
    render: ({ state }) => {
      if (state.recommendation) {
        return <RecommendationDisplay rec={state.recommendation} />;
      }

      const input = state.recommendation_input;
      if (input && (input.members || input.sum_insured || input.pincode)) {
        return (
          <div className="p-3 my-2 bg-gray-50 border rounded-lg text-xs space-y-1">
            <p className="font-semibold text-gray-600">Collected so far:</p>
            {input.members && (
              <p>Members: {Object.entries(input.members).map(([k, v]) => `${k} (${v})`).join(", ")}</p>
            )}
            {input.sum_insured && <p>Sum Insured: &#8377;{input.sum_insured.toLocaleString()}</p>}
            {input.pincode && <p>Pincode: {input.pincode}</p>}
          </div>
        );
      }

      return null;
    },
  });

  return (
    <div className="h-screen flex flex-col">
      <header className="bg-white border-b px-6 py-4">
        <h1 className="text-xl font-bold text-gray-900">
          Health Insurance Recommendations
        </h1>
        <p className="text-sm text-gray-500 mt-1">
          Chat with our AI to get personalized health insurance recommendations
        </p>
      </header>

      <div className="flex-1 relative">
        <InterruptHandler />
        <CopilotChat
          className="h-full"
          labels={{
            title: "Insurance Assistant",
            initial: "Hi! I can help you find the right health insurance plan. Just tell me you need a recommendation to get started.",
          }}
        />
      </div>
    </div>
  );
}
