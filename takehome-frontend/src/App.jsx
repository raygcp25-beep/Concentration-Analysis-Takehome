import React, { useState } from "react";
import axios from "axios";
import ConcentrationTable from "./components/ConcentrationTable";

export default function App() {
  const [file, setFile] = useState(null);
  const [groupBy, setGroupBy] = useState("product");
  const [aggBy, setAggBy] = useState("gross_profit");
  const [tableData, setTableData] = useState([]);
  const [columns, setColumns] = useState([]);
  const [insights, setInsights] = useState([]);
  const [resultFile, setResultFile] = useState(null);

  const handleUpload = async () => {
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);
    formData.append("group_by", groupBy);
    formData.append("agg_by", aggBy);

    // Upload file to backend
    const response = await axios.post("http://localhost:8000/upload/", formData);
    setResultFile(response.data.result_file);

    // Poll for results
    const interval = setInterval(async () => {
      const res = await axios.get("http://localhost:8000/results/", {
        params: { result_file: response.data.result_file }
      });
      if (res.data.status !== "pending") {
        console.log(res)
        setTableData(res.data.table);
        setColumns(res.data.columns);
        setInsights(res.data.insights);
        clearInterval(interval);
      }
    }, 2000);
  };

  return (
    <div className="max-w-6xl mx-auto p-6">
      <h1 className="text-2xl font-bold mb-6">Concentration Analysis</h1>

      <div className="flex gap-4 mb-4">
        <input
          type="file"
          onChange={(e) => setFile(e.target.files[0])}
          className="border p-1"
        />
        <input
          type="text"
          value={groupBy}
          onChange={(e) => setGroupBy(e.target.value)}
          placeholder="Group by column"
          className="border p-1"
        />
        <input
          type="text"
          value={aggBy}
          onChange={(e) => setAggBy(e.target.value)}
          placeholder="Aggregate by column"
          className="border p-1"
        />
        <button
          onClick={handleUpload}
          className="bg-blue-600 text-white px-4 py-2 rounded"
        >
          Analyze
        </button>
      </div>

      {tableData.length > 0 && (
        <ConcentrationTable columns={columns} data={tableData} insights={insights} />
      )}
    </div>
  );
}
