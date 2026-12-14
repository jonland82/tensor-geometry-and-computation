// Coordinates describe a designed opening view. Links and semantic scores are separate data.
const groups = [
  ['Foundations','#ffb662'], ['Wave dynamics','#53e2df'],
  ['Algorithms','#80b3ff','#123c83'], ['Learning','#ff8298'], ['Literature','#b1c5e0']
];
const papers = [
{
  id:'1', label:'Geometric conservation', group:0, pos:[.215,.22,-.25],
  title:'What Does a Reversible Computation Conserve?',
  file:'01-geometric-conservation/geometric_conservation_extended',
  tags:['Tensor prices','Reversibility','Deadlines'],
  intro:'What changes when a reversible gate moves a bit across a mile? Local operations preserve a geometric price. Communication can increase it.',
  findings:[
    ['Local conservation','A reversible operation at fixed sites cannot change the price. Both the operation and its inverse are local restrictions.'],
    ['The cost of copying','Copying n independent bits across a distance L costs nL in bit-distance. Sending their parity needs only one bit.'],
    ['Two limits on time','A receiver must wait for the farthest relevant input and for sufficient capacity to carry the required information.']
  ],
  math:[
    ['Wire price',"H_p(\\Delta_{uv}(q))=L\\log_2 q", 'A wire with q possible symbols costs its length L times its bit capacity.'],
    ['Communication bound',"\\Delta H_p\\leq \\sum_e \\ell_e\\log_2 q_e",'The increase in price cannot exceed the sum of the wire prices in the implementation.'],
    ['Copying with m slots',"\\tau_{\\rm copy}=\\left\\lceil n/m\\right\\rceil L/c",'Each message takes L/c time in transit. At most m messages are in flight at once.']
  ],
  scope:'Geometric price measures bits times distance. Physical energy and time need separate assumptions.',
  citations:['bennett','openai','cone']
},
{
  id:'2', label:'Speed limits', group:0, pos:[.514,.16,.13],
  title:'Can Computational Constraints Give Rise to a Universal Speed Limit?',
  file:'02-computational-speed-limit/computational_speed_limit',
  tags:['Tensor prices','Propagation','Causality'],
  intro:'Keeping an input record at each site reveals how far a gate reaches. A limit on that reach becomes a speed limit once a clock is specified.',
  findings:[
    ['A single test for gate price','A local duplicate of every input exposes the full price of the gate. A two-bit swap costs twice the separation.'],
    ['A cone of influence','If each step spans at most r and lasts at least δ, no dependency can propagate faster than r/δ.'],
    ['Observer agreement','A speed ceiling alone leaves open whether the same limiting speed holds in different frames.']
  ],
  math:[
    ['Influence bound',"\\|p_u-p_v\\|_2\\le K_p(F)=H_p(J_F)",'A change at u that alters the output at v costs at least their separation. The recorded tensor J includes every input and its output.'],
    ['Propagation in rounds',"\\|p_u-p_v\\|_2\\le Nr\\le \\frac{r}{\\delta}t",'A chain of N influences can cover at most Nr in elapsed time t.'],
    ['Total price increase',"\\Delta H\\le NME\\le\\frac{ME}{\\delta}t",'With at most M positive-price gates per round and budget E per gate, the price increase is bounded by elapsed time.']
  ],
  scope:'Rescaling all event times preserves the tensor prices. A lower limit on step duration is an extra hypothesis.',
  citations:['1','openai','lorentz']
},
{
  id:'3', label:'Maxwell waves', group:1, pos:[.426,.445,.39],
  title:'Can Tensor Geometry Determine the Speed of Light?',
  file:'03-computational-light/computational_light',
  tags:['Maxwell equations','Lattice walks','Propagation'],
  intro:'A reversible lattice carries two fronts. The faintest trace of a disturbance can outrun the wave that carries a lasting share of its energy.',
  findings:[
    ['Maxwell limit','A twelve-channel update yields the source-free Maxwell equations for smooth, divergence-free fields.'],
    ['Two propagation speeds','Persistent energy travels at most half a lattice spacing per tick. A trace reaches about 0.707 along a face diagonal.'],
    ['Why the two fronts differ','At the fastest points, each turn halves the amplitude. The full spectrum bounds the speed of wave packets at every wavelength.']
  ],
  math:[
    ['Transport speed',"v_{\\rm wave}=v_{\\rm transport}=\\frac{a}{2\\tau}",'With link length a and tick duration τ, the smooth wave and the outer limit for persistent energy share one speed.'],
    ['Support speed',"v_{\\rm support}=\\frac{a}{\\sqrt{2}\\,\\tau}",'Exact nonzero influence extends farther along a face diagonal. Its amplitude decays exponentially there.'],
    ['Local reflection',"C=2WW^{\\mathsf T}-I",'The isometry W encodes two three-component fields. Each cycle reflects the twelve coordinates, then streams them across the links.'],
    ['Dispersion relation',"\\cos^2\\theta=\\frac{1+c_1c_2+c_2c_3+c_3c_1}{4}",'Here cᵢ is the cosine of dimensionless momentum along axis i. The dispersive phases θ determine group velocities.']
  ],
  scope:'The speed follows from the chosen update rule and clock. Identifying it with vacuum light would require further physical assumptions.',
  citations:['2','mit','qca','si','weak']
},
{
  id:'4', label:'Decision speed', group:1, pos:[.234,.73,.04],
  title:'The Speed of a Decision',
  file:'04-decision-speed/decision_speed',
  tags:['Lattice walks','Noise','Readout'],
  intro:'When can a receiver tell two signals apart? A trace can arrive early, yet remain too small to distinguish from measurement error.',
  findings:[
    ['A sharp binary test','Opposite signals along the strongest input direction maximize separation at the receiver.'],
    ['The cost of early arrival','Maintaining any fixed speed above the Maxwell limit requires exponentially growing launch energy.'],
    ['Detector size matters','A growing collection region can capture a persistent fraction. At fixed energy a single distant detector eventually fails at all ticks.']
  ],
  math:[
    ['Reliable binary readout',"\\sqrt E\\,\\|A\\|_{\\rm op}>\\epsilon",'E bounds the energy of either launch. A maps it to the observation. The two error balls of radius ε must be disjoint.'],
    ['First arrival energy',"\\inf E_{\\rm first}=\\epsilon^2 4^{n-1}",'At an extreme face-diagonal vertex after an even number n of ticks, energy must strictly exceed this infimum.'],
    ['Exterior history',"\\sum_{j=0}^n\\sum_{|x|\\ge sn}\\|G_j(x)u\\|^2\\le B e^{-cn}\\|u\\|^2",'For each speed s above one half in lattice units, the total energy observed beyond sn through tick n decays exponentially.']
  ],
  scope:'The analysis assumes one launch and bounded adversarial error. Repeated independent Gaussian samples use a different decision rule.',
  citations:['3','tails']
},
{
  id:'5', label:'Progressive inference', group:2, pos:[.753,.348,-.16],
  title:'How Many Bits Before a Model Can Decide?',
  file:'05-progressive-inference/progressive_inference',
  tags:['Decision trees','Thresholds','Inference'],
  intro:'A sender streams a score. A receiver with a private threshold can stop once all scores consistent with the bits so far give the same answer.',
  findings:[
    ['Price each unresolved prefix','The average number of bits read equals the sum of unresolved probability mass across internal tree nodes.'],
    ['Choose the next split','Dynamic programming minimizes the mean read length for interval trees with a fixed depth limit.'],
    ['Split digits experiment','The optimized tree averages 1.605 bits against 1.845 for ordinary binary order. The depth cap rises from six to eight.']
  ],
  math:[
    ['Mean decision length',"\\mathbb E[L]=\\sum_{A\\ {\\rm internal}} U(A)",'U(A) is the probability of being in a prefix cell A and still needing another bit.'],
    ['Unresolved mass',"U(A)=\\Pr(X\\in A,\\ \\min A<T\\le\\max A)",'For score X and threshold T, the two endpoints give different answers precisely in this range.'],
    ['Uniform inputs',"\\mathbb E[L]=\\frac{2M-2-D}{M+1}",'For M equal to two to the power D and independent uniform inputs, midpoint splits minimize every deadline tail.']
  ],
  scope:'The count measures bits read until a certified decision. Stopping the transmitter would require a feedback mechanism.',
  citations:['2','4','hanna','quant']
},
{
  id:'6', label:'Learned communication', group:3, pos:[.515,.821,-.27],
  title:'Learning to Communicate Through a Reversible Medium',
  file:'06-learned-communication/learned_communication',
  tags:['MNIST','Lattice walks','Noise'],
  intro:'A classifier launches a single impulse into the walk. A noisy receiver must infer the digit. How much does joint neural training add?',
  findings:[
    ['Optimize the signal table','At (6, 6, 0) and tick 14, optimizing ten signal vectors raised mean MNIST accuracy from 43.57% to 74.84%.'],
    ['Joint training comparison','Fine-tuning the image network and signal vectors together reached 74.44% under the same conditions.'],
    ['Sequential decoding','Across five runs, the optimized code recovered all 50,000 transmitted labels by tick 16 at this site. The sender still made 1,205 digit errors.']
  ],
  math:[
    ['Observation model',"y=\\sqrt E\\,H_t(r)c_i+\\sigma z",'H is the walk transfer matrix for site (r, r, 0) at tick t. A unit codeword is scaled by the square root of energy E and observed in Gaussian noise.'],
    ['Receiver score',"\\ell_j=(y/\\sigma)^\\top Bc_j-\\tfrac12\\|Bc_j\\|^2",'B is the transfer matrix scaled by √E/σ. Choose the codeword with highest score under the Gaussian model.'],
    ['Stopping rule',"S_{(1)}-S_{(2)}\\ge\\log(9/\\delta)",'Stop when the leading accumulated score exceeds the runner-up by this margin. The wrong-symbol probability is bounded by δ for ten fixed codewords.']
  ],
  scope:'The sender sees the entire image. A guarantee on the transmitted symbol does not guarantee the source classifier is correct.',
  citations:['3','4','5','shao','mnist']
},
{
  id:'7', label:'Ordered comparison', group:2, pos:[.777,.67,.21],
  title:'One Extra Bit for Ordered Progressive Comparison',
  file:'07-initial-algorithm-exploration/potential-submission',
  tags:['Decision trees','Tensor prices','Thresholds'],
  intro:'Keeping scores in order can make a receiver wait. Allowing one extra bit of maximum depth gives an ordered tree a guarantee against any unrestricted tree.',
  findings:[
    ['A geometric stopping test','The average price of a restricted comparison table divided by link length is the probability of needing another bit.'],
    ['One extra bit','At one bit over minimum height, the best ordered tree reads at most three times the unrestricted optimal mean. An example forces a factor of two.'],
    ['Quadratic optimization','Monotone optimal cuts reduce the search to quadratic time for fixed extra depth. A seven-bit tree averaged 1.91 bits versus 2.59 on the MNIST ≥ 5 task.']
  ],
  math:[
    ['Unresolved probability',"\\frac{\\mathbb E\\, H(J[C_d(X),T])}{\\ell}=\\Pr(L_A>d)",'Restrict J to the candidate scores after d bits and the receiver’s threshold T. Rank one means resolved, rank two means undecided.'],
    ['Ordered conversion',"\\mathrm{ORD}_{B+1}\\le2\\,\\mathrm{OPT}+\\rho\\le3\\,\\mathrm{OPT}",'B is minimum height, the ceiling of log₂ M. OPT permits arbitrary trees. ρ is the probability that the threshold requires any bit.'],
    ['Optimization time',"O\\!\\left((1+s)M^2\\right)",'For M scores and s extra bits, the feasible widths and monotone cuts bound the number of split evaluations.']
  ],
  scope:'The guarantee concerns the supplied probability law. The tight worst-case factor at one extra bit is still between two and three.',
  citations:['openai','digits','mnist','roche','hanna','larmore','evans','yao']
}
];
