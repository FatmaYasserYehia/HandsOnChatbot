# Retrieval evaluation

How many questions have a passage containing the expected text among the first k results.
This measures retrieval only, not the quality of the generated answers.

| k | Easy questions | Hard questions |
|---|---|---|
| 2 | 4/4 | 10/20 |
| 4 | 4/4 | 14/20 |
| 8 | 4/4 | 15/20 |

## Hard questions

| Question | Expected text | Rank of first match |
|---|---|---|
| When is the midterm exam? | 8th of November | not in first 8 |
| How many students were caught cheating last year? | prosecuted five honor code | 1 |
| Do I have to attend the discussion sections? | sections is optional | 1 |
| Can I write my assignments in R? | welcome to use R | 4 |
| Who marks the homework? | combination of TAs and graders | 3 |
| Who defined learning in terms of experience, task and performance? | Tom Mitchell | 3 |
| Which early program became better at a board game than its author? | wrote a checkers program | 2 |
| How much code does it take to separate two overlapping voices? | one line of code | 8 |
| Which city do the house prices come from? | Portland, Oregon | 1 |
| Who built the car that learned to steer itself? | Dean Pomerleau | 3 |
| Which method reads every training example before each update? | look at your entire training set | not in first 8 |
| What should I use instead when there are millions of examples? | incremental gradient descent | not in first 8 |
| How can the best parameters be found directly, without iterating? | normal equation | not in first 8 |
| What makes a learning algorithm parametric? | fixed number of parameters | 2 |
| Which kind of algorithm must store all its data after training? | keep around an entire training set | not in first 8 |
| Does locally weighted regression solve overfitting? | same problems with locally weighted regression | 2 |
| Why is it reasonable to assume the errors are normally distributed? | central limit theorem | 1 |
| What is another name for the sigmoid? | called the logistic function | 2 |
| What is Newton's method used for? | algorithm for fitting logistic regression | 2 |
| Which TV station made the historical video? | WGBH | 1 |
