import tensorflow as tf

def describe_graph(graph_def):
    print("Nodes in the graph:")
    inputs = []
    outputs = []
    for node in graph_def.node:
        # Heuristics for Input
        if node.op == 'Placeholder':
            print(f"Potential Input: {node.name}, Shape: {node.attr.get('shape')}")
            inputs.append(node.name)
        
        # Heuristics for Output (usually Softmax or similar at the end, hard to detect purely by op without graph traversal, but usually not many keys)
        if 'Softmax' in node.op or 'Identity' in node.op:
             # Just print potential outputs logic is tricky, usually we look at what's NOT input to anything else
             pass
             
    # Print the last few nodes usually indicates output in a frozen graph
    print("\nLast 10 nodes in graph list:")
    for node in graph_def.node[-10:]:
        print(f"Node: {node.name} (Op: {node.op})")
        
def inspect_pb(pb_path):
    print(f"Inspecting {pb_path}...")
    with tf.io.gfile.GFile(pb_path, "rb") as f:
        graph_def = tf.compat.v1.GraphDef()
        graph_def.ParseFromString(f.read())
        
    describe_graph(graph_def)

if __name__ == "__main__":
    inspect_pb(r"D:\saved_model.pb")
