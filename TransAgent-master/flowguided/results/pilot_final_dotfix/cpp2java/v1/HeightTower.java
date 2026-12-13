import java.util.Stack;
import java.util.Vector;
    static int HeightTower(int n, int k, Vector<Integer> a) {
        Stack<Integer> st = new Stack<>();
        int totalHeight = 0;
        int i = 0;

        
        for (int j = 0; j < n; j++) {
            
            totalHeight += a.get(j);
            st.push(a.get(j));

            
            if (totalHeight > k) {
                
                int removeBoxes = i + 1;

                
                while (removeBoxes > 0 && !st.empty()) {
                    
                    totalHeight -= st.peek();
                    st.pop();
                    removeBoxes--;
                }

                
                i++;
            }
        }

        
        return totalHeight;
    }
