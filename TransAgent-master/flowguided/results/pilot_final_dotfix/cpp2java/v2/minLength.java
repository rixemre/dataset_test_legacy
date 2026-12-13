import java.util.Stack;
    static int minLength(String s) {
        Stack<Character> st = new Stack<>();
        
        for (char c : s.toCharArray()) {
            
            st.push(c);
            
            if (st.size() >= 2) {
                
                if ((st.get(st.size() - 2) == 'A' && st.get(st.size() - 1) == 'B') ||
                        (st.get(st.size() - 2) == 'C' && st.get(st.size() - 1) == 'D')) {
                    
                    st.pop();
                    
                    st.pop();
                }
            }
        }
        
        return st.size();
    }
