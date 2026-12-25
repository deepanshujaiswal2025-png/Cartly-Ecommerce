import {useEffect, useState} from 'react';
import api from '../api/axios.js';
import { Link, useNavigate, useParams } from 'react-router';

export default function EditProduct() {
    const {id}=useParams();
    const [form, setForm]=useState({
        title:"",
        description:"",
        price:"",
        category:"",
        image:"",
        stock:""
    });
    const allowedFields = ['title', 'description', 'price', 'category', 'image', 'stock'];
    const loadProduct=async()=>{
        try {
        const res = await api.get('/products');

        const product = res.data.find(
            (p) => p._id === id
        );

        if (!product) {
            alert('Product not found');
            navigate('/admin/products');
            return;
        }

        setForm({
            title: product.title || "",
            description: product.description || "",
            price: product.price ?? "",
            category: product.category || "",
            image: product.image || "",
            stock: product.stock ?? ""
        });

    } catch (er) {
        console.error('Error loading product:', er);
    }
    }
    useEffect(()=>{
        loadProduct();
    },[]);
    const handleChange =(e)=>{
        setForm({
            ...form, 
            [e.target.name]:e.target.value
        });
    };
    const handleSubmit=async(e)=>{
        e.preventDefault();
        await api.put(`/products/update/${id}`, form);
        alert("Product updated successfully");
        navigate('/admin/products');
    }
    return (
        <div className="max-w-lg mx-auto mt-10 bg-white p-6 shadow-lg rounded-xl">

    <h2 className="text-2xl font-bold mb-6 text-gray-800">
        Edit Product
    </h2>

    <form onSubmit={handleSubmit} className="space-y-4">

        {
            Object.keys(form).map((key) => (
                allowedFields.includes(key) && (
                    <input
                        key={key}
                        name={key}
                        value={form[key]}
                        onChange={handleChange}
                        placeholder={key}
                        className="w-full p-3 border border-gray-300 rounded-lg 
                        focus:outline-none focus:ring-2 focus:ring-blue-500 
                        focus:border-blue-500 transition duration-200"
                    />
                )
            ))
        }

        <button
            type="submit"
            className="w-full bg-blue-600 text-white font-semibold p-3 
            rounded-lg hover:bg-blue-700 transition duration-200 shadow-md"
        >
            Update Product
        </button>

    </form>
</div>
    );
}