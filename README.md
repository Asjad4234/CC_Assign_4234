# Compiler Construction Assignment

This project implements both **Predictive Parser (LL(1))** and **Shift-Reduce Parser** as required for the assignment.

## Files Structure

```
CC_Assign_4234/
├── ll1_parser.py          # LL(1) Predictive Parser implementation
├── shift_reduce_parser.py # Shift-Reduce Parser implementation
├── grammar1.txt           # Example grammar file
├── grammar2.txt           # LL(1) compliant grammar example
└── README.md              # This file
```

## Features Implemented

### LL(1) Predictive Parser (`ll1_parser.py`)

✅ **All Required Features:**
1. **Grammar Reading**: Reads grammar from text file
2. **Left Recursion Elimination**: Automatically eliminates left recursion
3. **Left Factoring**: Applies left factoring to resolve conflicts
4. **Set Computations**: Computes FIRST(), FOLLOW(), and NULLABLE() sets
5. **Parsing Table**: Constructs predictive parsing table
6. **Conflict Detection**: Identifies and reports parsing table conflicts
7. **Parsing Process**: Detailed step-by-step parsing with formatted table
8. **Parse Tree**: Constructs and displays parse tree
9. **Accept/Reject**: Determines if input string is accepted or rejected

**Output Format:**
- Step | Stack | Input String | Action | Rule
- Complete parsing trace
- Parse tree construction
- Conflict detection results

### Shift-Reduce Parser (`shift_reduce_parser.py`)

✅ **All Required Features:**
1. **Grammar Reading**: Reads grammar from text file
2. **Shift Operation**: Moves next input symbol onto stack
3. **Reduce Operation**: Replaces handle with corresponding non-terminal
4. **Conflict Detection**: Identifies Shift-Reduce and Reduce-Reduce conflicts
5. **Detailed Parsing**: Step-by-step parsing process
6. **Parse Tree**: Bottom-up parse tree construction
7. **Accept/Reject**: Determines if input is completely reduced to start symbol

**Output Format:**
- Step | Stack | Input String | Action | Associative Rule
- Complete parsing trace
- Conflict detection
- Parse tree construction

## How to Run

### Run Individual Parsers
```bash
# Run LL(1) Parser
python ll1_parser.py

# Run Shift-Reduce Parser
python shift_reduce_parser.py
```

## Grammar File Format

Create a text file with grammar rules in the following format:
```
# Comments start with #
S -> A B
A -> a | ε
B -> b | ε
```

**Example grammars:**
- `grammar1.txt`: Arithmetic expression grammar (with left recursion)
- `grammar2.txt`: Simple LL(1) compliant grammar

## Example Usage

### LL(1) Parser Example:
```
Grammar: S -> A B, A -> a | ε, B -> b | ε
Input: "a b"
Output: Shows complete parsing process with FIRST/FOLLOW sets, parsing table, and parse tree
```

### Shift-Reduce Parser Example:
```
Grammar: E -> E + T | T, T -> T * F | F, F -> ( E ) | id
Input: "id + id * id"
Output: Shows shift-reduce operations, conflict detection, and parse tree
```

## Key Features

### LL(1) Parser Features:
- ✅ Left recursion elimination
- ✅ Left factoring
- ✅ FIRST/FOLLOW/NULLABLE computation
- ✅ Predictive parsing table construction
- ✅ Conflict detection
- ✅ Detailed parsing trace
- ✅ Parse tree construction

### Shift-Reduce Parser Features:
- ✅ Shift and Reduce operations
- ✅ Handle detection
- ✅ Conflict detection (Shift-Reduce, Reduce-Reduce)
- ✅ Detailed parsing trace
- ✅ Parse tree construction
- ✅ Grammar analysis

## Requirements Met

Both parsers meet all assignment requirements:

1. ✅ Read grammar from text file
2. ✅ Read input string from user
3. ✅ Implement all required algorithms
4. ✅ Display detailed parsing process
5. ✅ Show parse tree construction
6. ✅ Determine accept/reject status
7. ✅ Handle conflicts appropriately
8. ✅ Provide formatted output tables

## Testing

The program includes example grammars and can be tested with various input strings. Both parsers provide comprehensive output showing all intermediate steps and final results.
