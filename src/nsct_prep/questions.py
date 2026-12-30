"""Question bank: curated NSCT-domain seeds + programmatic generators.

Curated seeds are original practice questions written for this project in the
style of the National Skill Competency Test (NSCT) for CS/SE graduates.
Generators produce parameterised variants (arithmetic, sequences, code-output,
complexity, binary/hex, probability) so the bank holds hundreds of unique,
auto-graded questions with worked explanations. Everything is offline.
"""
from __future__ import annotations
import hashlib, random
from .models import Question, DOMAINS

# (domain, topic, prompt, options, answer_index, explanation, difficulty)
SEEDS = [
# programming
("programming","oop","Which OOP principle lets a subclass provide its own implementation of a parent method?",["Encapsulation","Polymorphism","Abstraction","Inheritance"],1,"Overriding a parent method in a subclass is polymorphism.",-1.2),
("programming","pointers","In C, what does *p do when p is a pointer to int?",["Declares a pointer","Multiplies p","Dereferences p to access the value","Frees memory"],2,"The * operator dereferences a pointer.",-0.8),
("programming","recursion","What must every recursive function have to terminate?",["A loop","A base case","A global variable","Tail call"],1,"Without a base case recursion never stops.",-1.5),
("programming","memory","Which memory area holds local variables of a function?",["Heap","Stack","Data segment","Code segment"],1,"Locals live on the call stack.",-0.6),
("programming","exceptions","In Java, which block always executes whether or not an exception occurs?",["try","catch","finally","throw"],2,"finally runs in all paths.",-1.0),
("programming","strings","What is the output of len('NSCT') in Python?",["3","4","5","Error"],1,"'NSCT' has 4 characters.",-2.0),
("programming","oop","A class that cannot be instantiated directly is called:",["Final class","Abstract class","Static class","Sealed class"],1,"Abstract classes must be subclassed.",-0.4),
("programming","compilers","Which phase of compilation checks types?",["Lexical analysis","Semantic analysis","Code generation","Linking"],1,"Type checking is semantic analysis.",0.2),
("programming","concurrency","Two threads updating a shared counter without locks may cause:",["Deadlock only","Race condition","Stack overflow","Memory leak"],1,"Unsynchronised shared updates race.",0.0),
("programming","functional","A pure function is one that:",["Uses global state","Always returns same output for same input and has no side effects","Returns void","Is recursive"],1,"Purity = determinism + no side effects.",0.3),
("programming","oop","Which relationship does inheritance represent?",["has-a","is-a","uses-a","part-of"],1,"Inheritance models is-a.",-1.4),
("programming","errors","Accessing array index 10 of a size-5 array in C causes:",["Compile error","Undefined behaviour","Automatic resize","Null return"],1,"Out-of-bounds access is undefined behaviour in C.",0.1),
# dsa
("dsa","complexity","Binary search on a sorted array of n elements runs in:",["O(n)","O(log n)","O(n log n)","O(1)"],1,"Each step halves the range.",-1.3),
("dsa","sorting","Which sort is stable and O(n log n) worst case?",["Quick sort","Heap sort","Merge sort","Selection sort"],2,"Merge sort is stable with O(n log n) worst case.",-0.2),
("dsa","trees","In-order traversal of a BST yields keys in:",["Random order","Sorted order","Reverse order","Level order"],1,"In-order traversal of a BST is sorted.",-0.9),
("dsa","graphs","BFS uses which data structure?",["Stack","Queue","Heap","Hash table"],1,"BFS explores level by level using a queue.",-1.1),
("dsa","hashing","Average-case lookup in a good hash table is:",["O(n)","O(log n)","O(1)","O(n log n)"],2,"Hashing gives average O(1) lookup.",-1.0),
("dsa","stacks","Which expression form needs no parentheses?",["Infix","Postfix","Prefix with brackets","Algebraic"],1,"Postfix (RPN) needs no parentheses.",0.0),
("dsa","linked_lists","Inserting at the head of a singly linked list is:",["O(n)","O(1)","O(log n)","O(n^2)"],1,"Head insertion only rewires one pointer.",-0.7),
("dsa","dp","Dynamic programming applies when a problem has:",["Greedy choice only","Overlapping subproblems and optimal substructure","No subproblems","Random input"],1,"DP needs overlapping subproblems + optimal substructure.",0.2),
("dsa","heaps","Extracting the max from a binary max-heap costs:",["O(1)","O(log n)","O(n)","O(n log n)"],1,"Sift-down after extraction is O(log n).",-0.3),
("dsa","graphs","Dijkstra's algorithm fails with:",["Positive weights","Negative edge weights","Dense graphs","Undirected graphs"],1,"Negative weights break Dijkstra's greedy invariant.",0.4),
("dsa","complexity","T(n)=2T(n/2)+n solves to:",["O(n)","O(n log n)","O(n^2)","O(log n)"],1,"Master theorem case 2: O(n log n).",0.5),
("dsa","trees","A complete binary tree with n nodes has height about:",["n","log2 n","sqrt n","n/2"],1,"Complete trees are balanced: height ~log2 n.",-0.5),
# databases
("databases","normalisation","1NF requires:",["No partial dependency","Atomic attribute values","No transitive dependency","All keys composite"],1,"1NF = atomic values, no repeating groups.",-0.6),
("databases","sql","Which clause filters groups after GROUP BY?",["WHERE","HAVING","ORDER BY","LIMIT"],1,"HAVING filters aggregated groups.",-0.8),
("databases","keys","A candidate key is:",["Any foreign key","A minimal superkey","A nullable key","An index"],1,"Candidate key = minimal superkey.",0.0),
("databases","transactions","ACID 'I' stands for:",["Integrity","Isolation","Indexing","Inheritance"],1,"Isolation: concurrent transactions don't interfere.",-1.2),
("databases","joins","A LEFT JOIN returns:",["Only matching rows","All left rows plus matches","All right rows","Cartesian product"],1,"Left join keeps every left-side row.",-0.9),
("databases","indexing","A B-tree index mainly speeds up:",["Inserts","Range queries and lookups","Deletes only","Backups"],1,"B-trees support ordered range scans.",-0.4),
("databases","normalisation","Transitive dependency is removed in:",["1NF","2NF","3NF","BCNF only"],2,"3NF removes transitive dependencies.",0.1),
("databases","sql","COUNT(*) counts:",["Non-null values only","All rows including NULLs","Distinct rows","Columns"],1,"COUNT(*) counts rows regardless of NULLs.",-0.7),
("databases","design","An ER weak entity depends on:",["Its own key","An owner entity","A view","A trigger"],1,"Weak entities borrow identity from an owner.",0.3),
("databases","transactions","Dirty read means reading:",["Committed data","Uncommitted data of another transaction","Old backup","Indexed data"],1,"Dirty reads see uncommitted changes.",0.2),
("databases","sql","Which is NOT a DDL command?",["CREATE","ALTER","UPDATE","DROP"],2,"UPDATE is DML, not DDL.",-1.0),
("databases","nosql","CAP theorem says a distributed store can guarantee at most:",["All three of C, A, P","Two of consistency, availability, partition tolerance","Only consistency","Only availability"],1,"CAP: pick two of three under partition.",0.6),
# operating systems
("operating_systems","scheduling","Round-robin scheduling is designed for:",["Batch throughput","Fair time sharing","Real-time deadlines","I/O only"],1,"Time slices give fair sharing.",-0.8),
("operating_systems","memory","Thrashing occurs when:",["CPU is idle","System spends more time paging than executing","Disk is full","Cache is large"],1,"Excessive paging = thrashing.",-0.2),
("operating_systems","deadlock","Which is NOT a deadlock condition?",["Mutual exclusion","Hold and wait","Preemption","Circular wait"],2,"Deadlock needs no-preemption; preemption breaks it.",0.1),
("operating_systems","processes","A zombie process is one that:",["Is running","Has terminated but parent hasn't waited","Is blocked on I/O","Uses no memory"],1,"Zombie = exited, exit status not collected.",0.0),
("operating_systems","memory","Page fault happens when:",["Page is in RAM","Referenced page is not in memory","TLB hits","Cache misses"],1,"Missing page triggers a page fault.",-0.9),
("operating_systems","sync","A semaphore initialised to 1 used for mutual exclusion is a:",["Counting semaphore","Binary semaphore / mutex","Monitor","Barrier"],1,"Binary semaphore acts as a mutex.",-0.5),
("operating_systems","files","Inode stores:",["File name","File metadata and block pointers","Directory entries","User password"],1,"Inodes hold metadata, not names.",0.2),
("operating_systems","scheduling","FCFS scheduling can cause:",["Starvation of long jobs","Convoy effect","Priority inversion","Thrashing"],1,"Short jobs wait behind a long job: convoy effect.",0.0),
("operating_systems","memory","Virtual memory lets a process:",["Run faster always","Use address space larger than physical RAM","Avoid page faults","Skip the MMU"],1,"Virtual memory decouples address space from RAM.",-0.7),
("operating_systems","threads","Threads of one process share:",["Stack","Heap and global data","Registers","Program counter"],1,"Threads share heap/globals, own stack/registers.",-0.3),
("operating_systems","deadlock","Banker's algorithm is used for:",["Deadlock detection","Deadlock avoidance","Scheduling","Paging"],1,"Banker's algorithm avoids unsafe states.",0.3),
("operating_systems","io","DMA allows devices to:",["Use CPU for every byte","Transfer data to memory without CPU per byte","Replace RAM","Skip interrupts entirely"],1,"DMA moves blocks directly to memory.",0.1),
# networks
("networks","osi","Which OSI layer handles routing?",["Data link","Network","Transport","Session"],1,"Routing is the network layer (IP).",-1.1),
("networks","tcp","TCP provides:",["Unreliable datagrams","Reliable ordered byte stream","Broadcast","No flow control"],1,"TCP = reliable, ordered, flow-controlled.",-1.3),
("networks","dns","DNS primarily translates:",["IP to MAC","Domain names to IP addresses","Ports to services","URLs to HTML"],1,"DNS resolves names to IPs.",-1.6),
("networks","http","HTTP status 404 means:",["Server error","Not found","Redirect","Forbidden"],1,"404 = resource not found.",-1.8),
("networks","addressing","An IPv4 address is how many bits?",["32","64","128","16"],0,"IPv4 = 32 bits.",-1.5),
("networks","tcp","TCP three-way handshake order is:",["SYN, ACK, SYN-ACK","SYN, SYN-ACK, ACK","ACK, SYN, FIN","SYN, FIN, ACK"],1,"SYN -> SYN-ACK -> ACK.",-0.6),
("networks","security","TLS primarily provides:",["Compression","Confidentiality and integrity in transit","Routing","Caching"],1,"TLS encrypts and authenticates the channel.",-0.4),
("networks","osi","MAC addresses operate at which layer?",["Physical","Data link","Network","Application"],1,"MAC is data-link layer addressing.",-0.9),
("networks","udp","UDP is preferred for:",["File transfer","Live streaming / DNS queries","Email","Banking"],1,"Low latency matters more than reliability there.",-0.5),
("networks","routing","A default gateway is used to reach:",["Same-subnet hosts","Hosts on other networks","The DNS server only","Broadcast domain"],1,"Off-subnet traffic goes via the gateway.",-0.2),
("networks","http","Which HTTP method is idempotent and replaces a resource?",["POST","PUT","PATCH always","CONNECT"],1,"PUT replaces and is idempotent.",0.2),
("networks","security","A firewall that inspects connection state is:",["Packet filter only","Stateful inspection","Proxy only","NAT"],1,"Stateful firewalls track connections.",0.1),
# software engineering
("software_engineering","sdlc","Which model suits unclear, evolving requirements?",["Waterfall","Agile / iterative","V-model only","Big bang"],1,"Agile embraces changing requirements.",-1.0),
("software_engineering","testing","Unit testing verifies:",["Whole system","Smallest testable parts in isolation","User acceptance","Performance under load"],1,"Unit tests isolate components.",-1.4),
("software_engineering","design","High cohesion and low coupling generally mean:",["Worse design","Better, maintainable design","More bugs","Slower code"],1,"Cohesive, loosely coupled modules maintain well.",-0.5),
("software_engineering","patterns","Singleton pattern ensures:",["Many instances","Exactly one instance","No instances","Thread safety always"],1,"Singleton restricts to one instance.",-0.8),
("software_engineering","requirements","A non-functional requirement example:",["Login with email","System responds within 2 seconds","Add to cart","Print invoice"],1,"Response time is a quality attribute.",-0.3),
("software_engineering","testing","Regression testing checks that:",["New code works","Existing behaviour didn't break after changes","UI looks good","Load is handled"],1,"Regression = old features still pass.",-0.7),
("software_engineering","git","git merge vs rebase: rebase mainly:",["Deletes history","Replays commits for linear history","Creates a branch","Pushes code"],1,"Rebase rewrites onto a new base, linear history.",0.1),
("software_engineering","design","MVC separates:",["Database and network","Model, view and controller concerns","Frontend only","Tests and code"],1,"MVC splits data, presentation, control.",-0.9),
("software_engineering","agile","A sprint in Scrum is typically:",["1 day","1-4 weeks","6 months","1 year"],1,"Sprints are timeboxed 1-4 weeks.",-1.2),
("software_engineering","quality","Code review primarily improves:",["Compile speed","Defect detection and knowledge sharing","Disk usage","Licensing"],1,"Reviews catch defects early and spread knowledge.",-0.6),
("software_engineering","patterns","Observer pattern is used for:",["Creating objects","Event notification to subscribers","Sorting","Persistence"],1,"Observers get notified of state changes.",0.0),
("software_engineering","estimation","Story points estimate:",["Exact hours","Relative effort/complexity","Cost in rupees","Lines of code"],1,"Points are relative, not hours.",0.2),
# maths
("maths","probability","Probability of heads twice in two fair coin tosses?",["1/2","1/4","1/3","3/4"],1,"(1/2)^2 = 1/4.",-1.0),
("maths","sets","If |A|=10, |B|=6, |A and B|=3, then |A or B| =",["13","16","19","7"],0,"10+6-3=13.",-0.5),
("maths","logic","Contrapositive of 'if P then Q' is:",["If Q then P","If not Q then not P","If not P then not Q","P and Q"],1,"Contrapositive: not Q -> not P.",0.0),
("maths","number_theory","GCD(48, 36) =",["6","12","18","24"],1,"48=4*12, 36=3*12.",-0.8),
("maths","combinatorics","Ways to choose 2 from 5 people:",["10","20","25","5"],0,"C(5,2)=10.",-0.6),
("maths","algebra","If x^2=49 and x<0, x =",["7","-7","49","0"],1,"Negative root is -7.",-1.6),
("maths","probability","A die roll shows an even number with probability:",["1/6","1/3","1/2","2/3"],2,"3 even faces of 6.",-1.4),
("maths","sequences","Next term: 2, 6, 12, 20, ?",["28","30","32","26"],1,"Differences 4,6,8,10 -> 30.",-0.2),
("maths","logic","De Morgan: not(A and B) equals:",["not A and not B","not A or not B","A or B","A and not B"],1,"De Morgan flips and/or.",-0.1),
("maths","matrices","Determinant of [[2,0],[0,3]] =",["5","6","0","1"],1,"2*3-0=6.",-0.7),
("maths","probability","Bayes theorem updates probability using:",["Prior and likelihood","Only sample size","Mean only","Variance only"],0,"Posterior from prior x likelihood.",0.5),
("maths","number_theory","Which is prime?",["91","97","99","95"],1,"97 is prime; 91=7*13.",-0.4),
# verbal / analytical
("verbal_analytical","analogy","Book : Pages :: Wall : ?",["Room","Bricks","Paint","House"],1,"A wall is made of bricks as a book of pages.",-0.8),
("verbal_analytical","vocabulary","Synonym of 'rapid' is:",["Slow","Fast","Weak","Late"],1,"Rapid means fast.",-1.8),
("verbal_analytical","logic","All engineers are graduates. Ali is an engineer. Therefore Ali is:",["A manager","A graduate","Not a graduate","A student"],1,"Direct syllogism.",-1.2),
("verbal_analytical","series","Next: A, C, F, J, ?",["O","N","M","P"],0,"Gaps +2,+3,+4,+5 -> O.",0.0),
("verbal_analytical","vocabulary","Antonym of 'scarce' is:",["Rare","Abundant","Costly","Hidden"],1,"Scarce vs abundant.",-1.0),
("verbal_analytical","logic","If today is Wednesday, 10 days later is:",["Friday","Saturday","Sunday","Monday"],1,"10 mod 7 = 3; Wed+3 = Saturday.",-0.3),
("verbal_analytical","analogy","Doctor : Hospital :: Teacher : ?",["Book","School","Student","Exam"],1,"Workplace analogy.",-1.5),
("verbal_analytical","reasoning","5 machines make 5 parts in 5 minutes. 100 machines make 100 parts in:",["100 minutes","5 minutes","20 minutes","1 minute"],1,"Rate per machine is constant: 5 minutes.",0.2),
("verbal_analytical","vocabulary","'Candid' means:",["Deceptive","Frank and honest","Rude","Silent"],1,"Candid = frank.",-0.6),
("verbal_analytical","logic","Statement: No cats are dogs. Conclusion: No dogs are cats. This is:",["Invalid","Valid","Uncertain","Contradiction"],1,"'No A are B' converts validly.",0.1),
("verbal_analytical","series","Next: 3, 9, 27, 81, ?",["162","243","108","324"],1,"Multiply by 3 each time.",-1.1),
("verbal_analytical","reasoning","A train at 60 km/h covers 150 km in:",["2 hours","2.5 hours","3 hours","1.5 hours"],1,"150/60 = 2.5 hours.",-0.9),
]

def _qid(text): return "q-" + hashlib.sha1(text.encode()).hexdigest()[:10]

def curated_questions():
    out=[]
    for i,(dom,topic,prompt,opts,ans,expl,diff) in enumerate(SEEDS):
        out.append(Question(id=_qid(prompt),domain=dom,topic=topic,prompt=prompt,
                            options=list(opts),answer_index=ans,explanation=expl,
                            difficulty=diff,discrimination=1.0+ (i%5)*0.1,source="curated"))
    return out

def _opts(rng, correct, distractors):
    opts=[correct]+list(dict.fromkeys(d for d in distractors if d!=correct))[:3]
    while len(opts)<4: opts.append(str(int(correct)+len(opts)) if str(correct).lstrip('-').isdigit() else correct+"?")
    rng.shuffle(opts); return opts, opts.index(correct)

def generated_questions(seed=42, per_kind=40):
    """Parameterised generators -> hundreds of unique questions."""
    rng=random.Random(seed); out=[]
    def add(dom,topic,prompt,correct,distractors,expl,diff):
        opts,ans=_opts(rng,str(correct),[str(d) for d in distractors])
        out.append(Question(id=_qid(prompt+str(correct)),domain=dom,topic=topic,prompt=prompt,
                            options=opts,answer_index=ans,explanation=expl,
                            difficulty=round(diff,2),discrimination=1.1,source="generated"))
    for _ in range(per_kind):
        a,b=rng.randint(6,95),rng.randint(4,60)
        add("maths","arithmetic",f"What is {a} x {b}?",a*b,[a*b+a,a*b-b,(a+1)*b],f"{a} x {b} = {a*b}.",-1.5+rng.random())
        a,b=rng.randint(15,400),rng.randint(2,25)
        add("maths","percentages",f"What is {b}% of {a}?",round(a*b/100,2),[round(a*b/90,2),round(a*(b+5)/100,2),round(a*b/1000,2)],f"{b}% of {a} = {a}*{b}/100 = {round(a*b/100,2)}.",-0.8+rng.random())
        n=rng.randint(4,14); r=rng.randint(2,9); s=rng.randint(1,20)
        seq=[s+i*r for i in range(4)]
        add("maths","sequences",f"Next term: {seq[0]}, {seq[1]}, {seq[2]}, {seq[3]}, ?",seq[3]+r,[seq[3]+r+1,seq[3]+2*r,seq[3]+r-1],f"Common difference {r}, next is {seq[3]+r}.",-1.0+rng.random())
        n=rng.choice([8,16,32,64,128,256,512,1024,2048,4096])
        import math; lg=int(math.log2(n))
        add("dsa","complexity",f"Binary search over {n} sorted items needs at most about how many comparisons?",lg+1,[lg,n//2,lg*2],f"log2({n}) = {lg}, so about {lg+1} comparisons worst case.",-0.4+rng.random())
        x=rng.randint(2,30); y=rng.randint(2,30)
        add("programming","code_output",f"In Python, what is the output of print({x} // {y} + {x} % {y})?",x//y+x%y,[x//y,x%y+x//y+1,x/y],f"{x}//{y}={x//y} and {x}%{y}={x%y}, sum {x//y+x%y}.",-0.6+rng.random())
        n=rng.randint(10,250)
        add("programming","binary",f"Decimal {n} in binary is:",bin(n)[2:],[bin(n+1)[2:],bin(n-1)[2:],oct(n)[2:]],f"{n} = 0b{bin(n)[2:]}.",-0.2+rng.random())
        red,blue=rng.randint(1,9),rng.randint(1,9)
        add("maths","probability",f"A bag has {red} red and {blue} blue balls. P(red) = ?",f"{red}/{red+blue}",[f"{blue}/{red+blue}",f"{red}/{blue}",f"1/{red+blue}"],f"Favourable {red} of {red+blue} total.",-0.9+rng.random())
        a,b=rng.randint(3,40),rng.randint(3,40)
        import math as m; g=m.gcd(a,b)
        add("maths","number_theory",f"GCD({a}, {b}) = ?",g,[g+1,max(1,g-1),a*b//g if g else a],f"Greatest common divisor of {a} and {b} is {g}.",-0.5+rng.random())
        speed=rng.choice([30,40,50,60,80]); hrs=rng.randint(2,6)
        add("verbal_analytical","reasoning",f"A bus travels at {speed} km/h for {hrs} hours. Distance covered?",f"{speed*hrs} km",[f"{speed*hrs+speed} km",f"{speed+hrs} km",f"{speed*hrs//2} km"],f"Distance = speed x time = {speed} x {hrs} = {speed*hrs} km.",-1.2+rng.random())
        rows=rng.choice([100,1000,10000,100000])
        add("databases","indexing",f"A table has {rows} rows. A B-tree index lookup touches roughly how many levels (fan-out ~100)?",
            max(1,round(__import__('math').log(rows,100))+1),[rows//100,rows,50],
            "B-tree height grows logarithmically with fan-out.",0.3+rng.random())
    # de-duplicate by id
    seen={}; 
    for q in out: seen[q.id]=q
    return list(seen.values())

class QuestionBank:
    def __init__(self, questions=None):
        self.questions = questions if questions is not None else curated_questions()+generated_questions()
        self.by_id={q.id:q for q in self.questions}
    def __len__(self): return len(self.questions)
    def domains(self): return sorted({q.domain for q in self.questions})
    def by_domain(self,domain): return [q for q in self.questions if q.domain==domain]
    def get(self,qid): return self.by_id[qid]
    def stats(self):
        from collections import Counter
        return {"total":len(self),"by_domain":dict(Counter(q.domain for q in self.questions)),
                "curated":sum(1 for q in self.questions if q.source=="curated"),
                "generated":sum(1 for q in self.questions if q.source=="generated")}
