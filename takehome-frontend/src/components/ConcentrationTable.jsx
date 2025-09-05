import React from "react";

const indexMap = {
    "top_10%_count": "Top 10%",
    "top_20%_count": "Top 20%",
    "top_50%_count": "Top 50%",
}

export default function ConcentrationTable({ columns, data, insights }) {
    const table = data;
    const periods = Object.keys(table[0]).filter((k) => k !== "index");
    return (
        <div className="mt-6">
            <h2 className="text-lg font-semibold mb-2">Analysis Table</h2>
            <div className="mt-6 overflow-x-auto">
                <table className="w-full border-collapse border border-gray-400 bg-white text-gray-500 shadow">
                    <thead>
                        <tr>
                            <th className="border border-gray-400 p-2 text-gray-500 text-left">Concentration</th>
                            {periods.map((p) => (
                                <th key={p} className="border border-gray-400 p-2 text-gray-500 text-center">
                                    {p}
                                </th>
                            ))}
                        </tr>
                    </thead>
                    <tbody>
                        {table.map((row) => (
                            <tr key={row.index}>
                                <td className="border border-gray-400 p-2 text-gray-500 font-semibold">{indexMap[row.index]}</td>
                                {periods.map((p) => (
                                    <td key={p} className="border border-gray-400 p-2 text-gray-500 text-center">
                                        {row[p]}
                                    </td>
                                ))}
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>

            {insights && insights.length > 0 && (
                <div className="mt-4">
                    <h3 className="font-semibold mb-1">Insights</h3>
                    <ul className="list-disc list-inside">
                        {insights.map((insight, idx) => {
                            let color = "text-gray-800";
                            if (insight.startsWith("[RED]")) color = "text-red-600 font-semibold";
                            if (insight.startsWith("[GREEN]")) color = "text-green-600 font-semibold";
                            if (insight.startsWith("[YELLOW]")) color = "text-yellow-600 font-semibold";

                            return (
                                <li key={idx} className={`text-sm ${color}`}>
                                {insight}
                                </li>
                            );
                        })}
                    </ul>
                </div>
            )}
        </div>
    );
}
