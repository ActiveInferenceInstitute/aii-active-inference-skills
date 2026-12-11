# Reuse the release's native GNN RxInfer package to filter the same action tape.
using JSON
using RxInfer
using GnnRxInferModels: pomdp_model

function prefixes(data, transitions)
    observed = Int.(data["observations"]) .+ 1
    actions = Int.(data["actions"]) .+ 1
    a = [Float64(data["a"][obs][state]) for obs in 1:2, state in 1:2]
    b = [Float64(transitions[next][prev][action]) for next in 1:2, prev in 1:2, action in 1:2]
    d = Float64.(data["d"])
    [begin
        y = [[Float64(index == obs) for index in 1:2] for obs in observed[1:t]]
        result = infer(
            model=pomdp_model(A=a, B=b, D=d, u=actions[1:t-1], T=t),
            data=(y=y,), iterations=3, returnvars=KeepLast(), free_energy=true,
        )
        collect(probvec(last(result.posteriors[:s])))
    end for t in eachindex(observed)]
end

function main(args)
    length(args) == 1 || error("Usage: julia verify_axis.jl PYMDP_RECEIPT.json")
    data = JSON.parsefile(only(args))
    actual = prefixes(data, data["b"])
    swapped = prefixes(data, data["swapped"])
    largest_error(q, reference) =
        maximum(maximum(abs.(a .- b)) for (a, b) in zip(q, reference))
    @assert largest_error(actual, data["expected"]) <= data["atol"]
    @assert largest_error(actual, data["pymdp"]) <= data["atol"]
    @assert largest_error(swapped, data["expected"]) > 0.1
    @assert largest_error(swapped, data["pymdp_swapped"]) <= data["atol"]
    payload = Dict(
        "rxinfer" => actual,
        "rxinfer_max_abs_error" => largest_error(actual, data["expected"]),
        "pymdp_rxinfer_max_abs_error" => largest_error(actual, data["pymdp"]),
        "rxinfer_swapped" => swapped,
        "rxinfer_swapped_max_abs_error" => largest_error(swapped, data["expected"]),
        "julia_version" => string(VERSION),
        "rxinfer_version" => string(pkgversion(RxInfer)),
    )
    println(JSON.json(payload))
end

main(ARGS)
