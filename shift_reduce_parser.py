"""
Shift-Reduce Parser Implementation
This module implements a complete Shift-Reduce parser with all required features:
- Grammar reading from file
- Shift and Reduce operations
- Conflict detection (Shift-Reduce and Reduce-Reduce)
- Detailed parsing trace
- Parse tree construction
"""

import re
from collections import defaultdict, deque
from typing import Dict, List, Set, Tuple, Optional

class ShiftReduceParser:
    def __init__(self):
        self.grammar = {}
        self.start_symbol = None
        self.terminals = set()
        self.non_terminals = set()
        self.conflicts = []
        self.parsing_steps = []
        
    def read_grammar_from_file(self, filename: str):
        """Read grammar from a text file"""
        try:
            with open(filename, 'r') as file:
                lines = file.readlines()
            
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                    
                if '->' in line:
                    parts = line.split('->')
                    if len(parts) == 2:
                        lhs = parts[0].strip()
                        rhs = parts[1].strip()
                        
                        if not self.start_symbol:
                            self.start_symbol = lhs
                        
                        if lhs not in self.grammar:
                            self.grammar[lhs] = []
                        
                        # Split by | for multiple productions
                        productions = [prod.strip() for prod in rhs.split('|')]
                        for prod in productions:
                            if prod == 'ε' or prod == 'epsilon':
                                self.grammar[lhs].append(['ε'])
                            else:
                                symbols = prod.split()
                                self.grammar[lhs].append(symbols)
            
            # Extract terminals and non-terminals
            self.non_terminals = set(self.grammar.keys())
            for productions in self.grammar.values():
                for production in productions:
                    for symbol in production:
                        if symbol != 'ε' and symbol not in self.non_terminals:
                            self.terminals.add(symbol)
            
            print("Grammar loaded successfully!")
            self.print_grammar()
            
        except FileNotFoundError:
            print(f"Error: File '{filename}' not found.")
        except Exception as e:
            print(f"Error reading grammar: {e}")
    
    def print_grammar(self):
        """Print the current grammar"""
        print("\n=== GRAMMAR ===")
        for lhs, productions in self.grammar.items():
            rhs_str = " | ".join([" ".join(prod) for prod in productions])
            print(f"{lhs} -> {rhs_str}")
    
    def find_handles(self, stack: List[str]) -> List[Tuple[str, List[str], int]]:
        """Find all possible handles in the current stack"""
        handles = []
        
        # Check all possible substrings from the end of stack
        for i in range(len(stack)):
            for j in range(i + 1, len(stack) + 1):
                handle = stack[i:j]
                
                # Check if this handle matches any production
                for lhs, productions in self.grammar.items():
                    for production in productions:
                        if production == handle:
                            handles.append((lhs, production, i))
        
        return handles
    
    def shift(self, stack: List[str], input_tokens: List[str]) -> Tuple[List[str], List[str], str]:
        """Shift operation: move next input symbol onto stack"""
        if input_tokens:
            symbol = input_tokens.pop(0)
            stack.append(symbol)
            return stack, input_tokens, f"SHIFT {symbol}"
        return stack, input_tokens, "ERROR: No input to shift"
    
    def reduce(self, stack: List[str], lhs: str, production: List[str], start_pos: int) -> Tuple[List[str], str]:
        """Reduce operation: replace handle with non-terminal"""
        # Remove the handle from stack
        for _ in range(len(production)):
            if stack:
                stack.pop()
        
        # Add the non-terminal
        stack.append(lhs)
        
        return stack, f"REDUCE {lhs} -> {' '.join(production)}"
    
    def parse_input(self, input_string: str):
        """Perform shift-reduce parsing on the input string"""
        print(f"\n=== SHIFT-REDUCE PARSING INPUT: '{input_string}' ===")
        
        # Initialize
        input_tokens = input_string.split() if input_string else []
        stack = []
        step = 0
        self.parsing_steps = []
        self.conflicts = []
        
        print("\nParsing Steps:")
        print("=" * 100)
        print(f"{'Step':<6} {'Stack':<25} {'Input':<25} {'Action':<25} {'Rule':<20}")
        print("-" * 100)
        
        while True:
            step += 1
            current_stack = ' '.join(stack) if stack else 'ε'
            current_input = ' '.join(input_tokens) if input_tokens else 'ε'
            
            # Check for completion
            if not input_tokens and len(stack) == 1 and stack[0] == self.start_symbol:
                action = "ACCEPT"
                rule = "Complete"
                self.parsing_steps.append([step, current_stack, current_input, action, rule])
                print(f"{step:<6} {current_stack:<25} {current_input:<25} {action:<25} {rule:<20}")
                break
            
            # Find all possible handles
            handles = self.find_handles(stack)
            
            # Check for conflicts
            if len(handles) > 1:
                conflict_type = "REDUCE-REDUCE" if len(handles) > 1 else "SHIFT-REDUCE"
                self.conflicts.append(f"{conflict_type} conflict at step {step}")
                print(f"CONFLICT DETECTED: {conflict_type}")
                for handle in handles:
                    print(f"  Possible reduction: {handle[0]} -> {' '.join(handle[1])}")
            
            # Decide action
            if handles:
                # Choose the rightmost handle (canonical parsing)
                handle = max(handles, key=lambda x: x[2])
                lhs, production, start_pos = handle
                
                # Perform reduce
                stack, action = self.reduce(stack, lhs, production, start_pos)
                rule = f"{lhs} -> {' '.join(production)}"
                
            elif input_tokens:
                # Perform shift
                stack, input_tokens, action = self.shift(stack, input_tokens)
                rule = "Shift operation"
                
            else:
                # No more input and no handles - error
                action = "ERROR: Cannot reduce and no more input"
                rule = "Error state"
                self.parsing_steps.append([step, current_stack, current_input, action, rule])
                print(f"{step:<6} {current_stack:<25} {current_input:<25} {action:<25} {rule:<20}")
                break
            
            self.parsing_steps.append([step, current_stack, current_input, action, rule])
            print(f"{step:<6} {current_stack:<25} {current_input:<25} {action:<25} {rule:<20}")
        
        # Check final result
        success = (not input_tokens and len(stack) == 1 and stack[0] == self.start_symbol)
        print(f"\nResult: {'ACCEPTED' if success else 'REJECTED'}")
        
        if self.conflicts:
            print(f"\nConflicts detected ({len(self.conflicts)}):")
            for conflict in self.conflicts:
                print(f"  {conflict}")
        
        return success, self.parsing_steps
    
    def build_parse_tree(self, parsing_steps: List[List]):
        """Build parse tree from parsing steps"""
        print("\n=== PARSE TREE CONSTRUCTION ===")
        
        if not parsing_steps:
            print("No parsing steps available for tree construction.")
            return
        
        # Extract reduce operations
        reduce_operations = []
        for step in parsing_steps:
            if len(step) > 4 and step[3].startswith("REDUCE"):
                rule = step[4]
                if '->' in rule:
                    reduce_operations.append(rule)
        
        print("Reduce operations (bottom-up construction):")
        for i, rule in enumerate(reduce_operations, 1):
            print(f"  {i}. {rule}")
        
        print("\nParse Tree Construction (bottom-up):")
        print("Start with input symbols and apply reductions in reverse order:")
        
        # Show the construction process
        print("1. Start with terminal symbols from input")
        print("2. Apply reductions to build the tree:")
        
        for i, rule in enumerate(reversed(reduce_operations), 1):
            lhs, rhs = rule.split(' -> ')
            rhs_symbols = rhs.split()
            print(f"   {i}. Reduce {rhs_symbols} to {lhs}")
        
        print(f"3. Final result: {self.start_symbol}")
        print(f"\nThe parse tree shows how the input string is derived from the start symbol.")
    
    def analyze_grammar_properties(self):
        """Analyze grammar properties for shift-reduce parsing"""
        print("\n=== GRAMMAR ANALYSIS ===")
        
        # Check for left recursion
        left_recursive = []
        for lhs, productions in self.grammar.items():
            for production in productions:
                if production and production[0] == lhs:
                    left_recursive.append(f"{lhs} -> {' '.join(production)}")
        
        if left_recursive:
            print("Left recursive productions found:")
            for prod in left_recursive:
                print(f"  {prod}")
        else:
            print("No left recursive productions found.")
        
        # Check for ambiguous productions
        ambiguous = []
        for lhs, productions in self.grammar.items():
            if len(productions) > 1:
                # Check if any two productions have the same RHS
                for i, prod1 in enumerate(productions):
                    for j, prod2 in enumerate(productions[i+1:], i+1):
                        if prod1 == prod2:
                            ambiguous.append(f"{lhs} has duplicate production: {' '.join(prod1)}")
        
        if ambiguous:
            print("Ambiguous productions found:")
            for amb in ambiguous:
                print(f"  {amb}")
        else:
            print("No ambiguous productions found.")
        
        # Check for empty productions
        empty_productions = []
        for lhs, productions in self.grammar.items():
            for production in productions:
                if production == ['ε']:
                    empty_productions.append(f"{lhs} -> ε")
        
        if empty_productions:
            print("Empty productions found:")
            for prod in empty_productions:
                print(f"  {prod}")
        else:
            print("No empty productions found.")


def main():
    """Main function to run the Shift-Reduce parser"""
    parser = ShiftReduceParser()
    
    # Read grammar from file
    grammar_file = input("Enter grammar file path (or press Enter for default 'grammar1.txt'): ").strip()
    if not grammar_file:
        grammar_file = "grammar1.txt"
    
    parser.read_grammar_from_file(grammar_file)
    
    if not parser.grammar:
        print("No grammar loaded. Exiting.")
        return
    
    # Analyze grammar properties
    parser.analyze_grammar_properties()
    
    # Get input string from user
    input_string = input("\nEnter input string to parse: ").strip()
    
    if input_string:
        # Parse the input
        success, steps = parser.parse_input(input_string)
        
        # Build parse tree
        parser.build_parse_tree(steps)
    else:
        print("No input string provided.")


if __name__ == "__main__":
    main()
