# Skill priority and MCP writers

Date: 2026-12-20

The five vendor skill sets overlap on schematic, layout, ERC/DRC, and export.
`PCB/AGENTS.md` sets the order. Vendor files stay unchanged.

Only `mixelpixx/KiCAD-MCP-Server` may write KiCad files.
`pcbparts` is read-only catalog search.
SheetsData stays disconnected until the user approves OAuth or an API key and paid calls.
